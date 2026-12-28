import sys
import types
from unittest import mock

import pytest
import sqlalchemy as sa
import sqlalchemy.exc
from sqlalchemy import Column, ForeignKey, Integer, MetaData, String, Table, text, UniqueConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from pytest_mock_resources import postgres_fixture, redshift_fixture
from pytest_mock_resources.fixture.postgres import fixture as pg_fixture
from pytest_mock_resources.fixture.redshift import fixture as rs_fixture
from pytest_mock_resources.fixture.redshift.patch import psycopg2 as rs_psycopg2
from pytest_mock_resources.fixture.redshift.patch import sqlalchemy as rs_sqlalchemy
from pytest_mock_resources.fixture.redshift.patch.redshift_ddl import (
    is_alter_table,
    is_create_table,
    is_redshift_ddl,
    rewrite_redshift_ddl,
    strip_redshift_table_options,
)
from pytest_mock_resources.sqlalchemy.compat import declarative_base


class TestStripRedshiftTableOptions:
    def test_strip_distkey(self):
        sql = "CREATE TABLE t (c INT) DISTKEY(c)"
        assert strip_redshift_table_options(sql) == "CREATE TABLE t (c INT)"

    def test_strip_sortkey_single_column(self):
        sql = "CREATE TABLE t (c INT) SORTKEY(c)"
        assert strip_redshift_table_options(sql) == "CREATE TABLE t (c INT)"

    def test_strip_sortkey_multiple_columns(self):
        sql = "CREATE TABLE t (c1 INT, c2 INT) SORTKEY(c1, c2)"
        assert strip_redshift_table_options(sql) == "CREATE TABLE t (c1 INT, c2 INT)"

    def test_strip_compound_sortkey(self):
        sql = "CREATE TABLE t (c1 INT, c2 INT) COMPOUND SORTKEY(c1, c2)"
        assert strip_redshift_table_options(sql) == "CREATE TABLE t (c1 INT, c2 INT)"

    def test_strip_interleaved_sortkey(self):
        sql = "CREATE TABLE t (c1 INT, c2 INT) INTERLEAVED SORTKEY(c1, c2)"
        assert strip_redshift_table_options(sql) == "CREATE TABLE t (c1 INT, c2 INT)"

    def test_strip_sortkey_auto(self):
        sql = "CREATE TABLE t (c INT) SORTKEY AUTO"
        assert strip_redshift_table_options(sql) == "CREATE TABLE t (c INT)"

    @pytest.mark.parametrize("style", ["AUTO", "EVEN", "KEY", "ALL"])
    def test_strip_diststyle(self, style):
        sql = f"CREATE TABLE t (c INT) DISTSTYLE {style}"
        assert strip_redshift_table_options(sql) == "CREATE TABLE t (c INT)"

    def test_strip_distkey_and_sortkey_combined(self):
        sql = "CREATE TABLE t (c1 INT, c2 VARCHAR(20)) DISTKEY(c1) SORTKEY(c1, c2);"
        assert strip_redshift_table_options(sql) == "CREATE TABLE t (c1 INT, c2 VARCHAR(20));"

    def test_strip_case_insensitive(self):
        sql = "create table t (c int) distkey(c) sortkey(c)"
        assert strip_redshift_table_options(sql) == "create table t (c int)"

    def test_passthrough_when_no_redshift_clauses(self):
        sql = "CREATE TABLE t (c INT)"
        assert strip_redshift_table_options(sql) == sql

    def test_does_not_match_keywords_inside_identifiers(self):
        sql = (
            "CREATE TABLE example_distkey_sortkey "
            "(col1 INT, col2 VARCHAR(20)) DISTKEY(col1) SORTKEY(col1, col2);"
        )
        expected = "CREATE TABLE example_distkey_sortkey (col1 INT, col2 VARCHAR(20));"
        assert strip_redshift_table_options(sql) == expected


class TestIsCreateTable:
    def test_matches_create_table(self):
        assert is_create_table("CREATE TABLE t (c INT)")

    def test_matches_create_temp_table(self):
        assert is_create_table("CREATE TEMP TABLE t (c INT)")

    def test_matches_create_temporary_table(self):
        assert is_create_table("CREATE TEMPORARY TABLE t (c INT)")

    def test_matches_with_leading_whitespace(self):
        assert is_create_table("  \n  CREATE TABLE t (c INT)")

    def test_matches_with_leading_comments(self):
        assert is_create_table("-- header\nCREATE TABLE t (c INT)")
        assert is_create_table("/* block */ CREATE TABLE t (c INT)")

    def test_case_insensitive(self):
        assert is_create_table("create table t (c INT)")

    def test_rejects_select(self):
        assert not is_create_table("SELECT * FROM t")

    def test_rejects_insert(self):
        assert not is_create_table("INSERT INTO t VALUES (1)")

    def test_rejects_create_index(self):
        assert not is_create_table("CREATE INDEX idx ON t (c)")


class TestIsAlterTableAndRedshiftDDL:
    def test_is_alter_table(self):
        assert is_alter_table("ALTER TABLE t ADD PRIMARY KEY (id)")
        assert is_alter_table("  \n  alter table t add column c int")
        assert is_alter_table("-- comment\nALTER TABLE t ADD UNIQUE (c)")
        assert is_alter_table("/* comment */ ALTER TABLE t ADD UNIQUE (c)")
        assert not is_alter_table("CREATE TABLE t (c INT)")
        assert not is_alter_table("SELECT * FROM t")
        assert not is_alter_table("ALTER VIEW v RENAME TO v2")

    def test_is_redshift_ddl(self):
        assert is_redshift_ddl("CREATE TABLE t (c INT)")
        assert is_redshift_ddl("CREATE TEMP TABLE t (c INT)")
        assert is_redshift_ddl("CREATE UNLOGGED TABLE t (c INT)")
        assert is_redshift_ddl("ALTER TABLE t ADD PRIMARY KEY (c)")
        assert not is_redshift_ddl("SELECT 1")
        assert not is_redshift_ddl("INSERT INTO t VALUES (1)")
        assert not is_redshift_ddl("DROP TABLE t")
        assert not is_redshift_ddl("CREATE INDEX idx ON t (c)")
        assert not is_redshift_ddl("CREATE FUNCTION f() RETURNS INT AS $$ SELECT 1 $$ LANGUAGE SQL")


class TestRewriteRedshiftDDL:
    @pytest.mark.parametrize(
        "sql,expected",
        [
            # Inline PRIMARY KEY becomes NOT NULL (without duplicating existing NOT NULL).
            (
                "CREATE TABLE t (id INT PRIMARY KEY, name VARCHAR(50))",
                "CREATE TABLE t (id INT NOT NULL, name VARCHAR(50))",
            ),
            (
                "CREATE TABLE t (id INT NOT NULL PRIMARY KEY, name VARCHAR(50))",
                "CREATE TABLE t (id INT NOT NULL, name VARCHAR(50))",
            ),
            (
                "CREATE TABLE t (id INT CONSTRAINT pk_t PRIMARY KEY)",
                "CREATE TABLE t (id INT NOT NULL)",
            ),
            # SERIAL types are preserved for PostgreSQL 9.6 compatibility.
            (
                "CREATE TABLE t (id SERIAL NOT NULL, PRIMARY KEY (id))",
                "CREATE TABLE t (id SERIAL NOT NULL)",
            ),
            (
                "CREATE TABLE t (id BIGSERIAL PRIMARY KEY)",
                "CREATE TABLE t (id BIGSERIAL NOT NULL)",
            ),
            (
                "CREATE TABLE t (id SMALLSERIAL PRIMARY KEY)",
                "CREATE TABLE t (id SMALLSERIAL NOT NULL)",
            ),
            # Table-level single & composite PRIMARY KEY retain NOT NULL on all key columns.
            (
                "CREATE TABLE t (id INT, name VARCHAR(50), PRIMARY KEY (id))",
                "CREATE TABLE t (id INT NOT NULL, name VARCHAR(50))",
            ),
            (
                "CREATE TABLE t (a INT, b INT, c TEXT, PRIMARY KEY (a, b))",
                "CREATE TABLE t (a INT NOT NULL, b INT NOT NULL, c TEXT)",
            ),
            (
                "CREATE TABLE t (a INT NOT NULL, b INT, CONSTRAINT pk_t PRIMARY KEY (a, b))",
                "CREATE TABLE t (a INT NOT NULL, b INT NOT NULL)",
            ),
            (
                "CREATE TABLE t (a INT NULL, b INT, PRIMARY KEY (a, b))",
                "CREATE TABLE t (a INT NOT NULL, b INT NOT NULL)",
            ),
            (
                'CREATE TABLE t ("Id" INT, "Name" TEXT, PRIMARY KEY ("Id"))',
                'CREATE TABLE t ("Id" INT NOT NULL, "Name" TEXT)',
            ),
            (
                "CREATE TABLE t (id INT, PRIMARY KEY (ID))",
                "CREATE TABLE t (id INT NOT NULL)",
            ),
            # Inline and table-level UNIQUE constraints (do NOT add NOT NULL).
            (
                "CREATE TABLE t (id INT, email VARCHAR(100) UNIQUE)",
                "CREATE TABLE t (id INT, email VARCHAR(100))",
            ),
            (
                "CREATE TABLE t (id INT, email VARCHAR(100) NOT NULL UNIQUE)",
                "CREATE TABLE t (id INT, email VARCHAR(100) NOT NULL)",
            ),
            (
                "CREATE TABLE t (id INT, email VARCHAR(100) CONSTRAINT uq_email UNIQUE)",
                "CREATE TABLE t (id INT, email VARCHAR(100))",
            ),
            (
                "CREATE TABLE t (a INT, b INT, UNIQUE (a, b))",
                "CREATE TABLE t (a INT, b INT)",
            ),
            (
                "CREATE TABLE t (a INT, b INT, CONSTRAINT uq_ab UNIQUE (a, b))",
                "CREATE TABLE t (a INT, b INT)",
            ),
            # Inline REFERENCES and table-level FOREIGN KEY constraints.
            (
                "CREATE TABLE child (id INT, pid INT REFERENCES parent(id))",
                "CREATE TABLE child (id INT, pid INT)",
            ),
            (
                "CREATE TABLE child (id INT, pid INT NOT NULL "
                "REFERENCES parent(id) ON DELETE CASCADE)",
                "CREATE TABLE child (id INT, pid INT NOT NULL)",
            ),
            (
                "CREATE TABLE child (id INT, pid INT "
                "CONSTRAINT fk_p REFERENCES myschema.parent(id))",
                "CREATE TABLE child (id INT, pid INT)",
            ),
            (
                "CREATE TABLE child (id INT, pid INT, FOREIGN KEY (pid) REFERENCES parent(id))",
                "CREATE TABLE child (id INT, pid INT)",
            ),
            (
                "CREATE TABLE child (id INT, pid INT, "
                "CONSTRAINT fk_p FOREIGN KEY (pid) REFERENCES parent(id) ON DELETE SET NULL)",
                "CREATE TABLE child (id INT, pid INT)",
            ),
            # Preserve CHECK, DEFAULT, and NOT NULL while stripping PK/UNIQUE/FK.
            (
                "CREATE TABLE t (id INT PRIMARY KEY, x INT DEFAULT 0 CHECK (x > 0), "
                "email VARCHAR(100) UNIQUE, CONSTRAINT chk_id CHECK (id >= 0))",
                "CREATE TABLE t (id INT NOT NULL, x INT DEFAULT 0 CHECK (x > 0), "
                "email VARCHAR(100), CONSTRAINT chk_id CHECK (id >= 0))",
            ),
            # Combined with Redshift DISTKEY / SORTKEY / DISTSTYLE options.
            (
                "CREATE TABLE t (id INT PRIMARY KEY, email VARCHAR(50) UNIQUE, "
                "pid INT REFERENCES parent(id)) "
                "DISTSTYLE KEY DISTKEY(id) COMPOUND SORTKEY(id, email)",
                "CREATE TABLE t (id INT NOT NULL, email VARCHAR(50), pid INT)",
            ),
            (
                "CREATE TEMP TABLE IF NOT EXISTS myschema.t (id INT PRIMARY KEY) DISTSTYLE ALL",
                "CREATE TEMPORARY TABLE IF NOT EXISTS myschema.t (id INT NOT NULL)",
            ),
            # ALTER TABLE adding unenforced constraints becomes no-op.
            ("ALTER TABLE t ADD PRIMARY KEY (id)", "SELECT 1"),
            ("ALTER TABLE t ADD CONSTRAINT pk_t PRIMARY KEY (a, b)", "SELECT 1"),
            ("ALTER TABLE t ADD UNIQUE (email)", "SELECT 1"),
            ("ALTER TABLE t ADD CONSTRAINT uq_email UNIQUE (email)", "SELECT 1"),
            ("ALTER TABLE t ADD FOREIGN KEY (pid) REFERENCES parent(id)", "SELECT 1"),
            (
                "ALTER TABLE t ADD CONSTRAINT fk_p "
                "FOREIGN KEY (pid) REFERENCES parent(id) ON DELETE CASCADE",
                "SELECT 1",
            ),
            ("ALTER TABLE t ADD CONSTRAINT pk_t PRIMARY KEY (id) NOT DEFERRABLE", "SELECT 1"),
            (
                "ALTER TABLE t ADD CONSTRAINT pk_t PRIMARY KEY (id), "
                "ADD CONSTRAINT uq_email UNIQUE (email)",
                "SELECT 1",
            ),
            # ALTER TABLE ADD COLUMN preserved (and inline PK/UNIQUE/FK stripped).
            ("ALTER TABLE t ADD COLUMN c INT", "ALTER TABLE t ADD COLUMN c INT"),
            (
                "ALTER TABLE t ADD COLUMN c INT NOT NULL DEFAULT 0",
                "ALTER TABLE t ADD COLUMN c INT NOT NULL DEFAULT 0",
            ),
            (
                "ALTER TABLE t ADD COLUMN c INT PRIMARY KEY",
                "ALTER TABLE t ADD COLUMN c INT NOT NULL",
            ),
            ("ALTER TABLE t ADD COLUMN c INT UNIQUE", "ALTER TABLE t ADD COLUMN c INT"),
            (
                "ALTER TABLE t ADD COLUMN c INT REFERENCES parent(id)",
                "ALTER TABLE t ADD COLUMN c INT",
            ),
            # Multi-action ALTER TABLE drops only unenforced constraint actions.
            (
                "ALTER TABLE t ADD COLUMN c INT, ADD CONSTRAINT pk_t PRIMARY KEY (id)",
                "ALTER TABLE t ADD COLUMN c INT",
            ),
            (
                "ALTER TABLE t ADD COLUMN c INT, ADD CONSTRAINT pk_t PRIMARY KEY (c)",
                "ALTER TABLE t ADD COLUMN c INT NOT NULL",
            ),
            (
                "ALTER TABLE t ADD CONSTRAINT chk_x CHECK (x > 0), "
                "ADD CONSTRAINT pk_t PRIMARY KEY (id)",
                "ALTER TABLE t ADD CONSTRAINT chk_x CHECK (x > 0)",
            ),
            (
                "ALTER TABLE t ADD CONSTRAINT chk_x CHECK (x > 0)",
                "ALTER TABLE t ADD CONSTRAINT chk_x CHECK (x > 0)",
            ),
            # Multi-statement DDL.
            (
                "CREATE TABLE a (id INT PRIMARY KEY); CREATE TABLE b (id INT REFERENCES a(id));",
                "CREATE TABLE a (id INT NOT NULL); CREATE TABLE b (id INT)",
            ),
        ],
    )
    def test_rewrite_constraints(self, sql, expected):
        rewritten = rewrite_redshift_ddl(sql)
        assert rewritten == expected
        # Rewriting is idempotent (important when both SQLAlchemy and psycopg2 hooks run).
        assert rewrite_redshift_ddl(rewritten) == rewritten

    def test_rewrite_sqlalchemy_compiled_ddl(self):
        metadata = MetaData()
        parent = Table(
            "parent",
            metadata,
            Column("id", Integer, primary_key=True),
            Column("email", String(100), unique=True, nullable=False),
            Column("code", String(20), unique=True),
        )
        child = Table(
            "child",
            metadata,
            Column("a", Integer, primary_key=True),
            Column("b", Integer, primary_key=True),
            Column("parent_id", Integer, ForeignKey("parent.id", ondelete="CASCADE")),
            Column("x", Integer),
            Column("y", Integer),
            UniqueConstraint("x", "y", name="uq_child_xy"),
        )
        dialect = postgresql.dialect()
        parent_ddl = str(CreateTable(parent).compile(dialect=dialect))
        child_ddl = str(CreateTable(child).compile(dialect=dialect))

        assert rewrite_redshift_ddl(parent_ddl) == (
            "CREATE TABLE parent ("
            "id SERIAL NOT NULL, email VARCHAR(100) NOT NULL, code VARCHAR(20))"
        )
        assert rewrite_redshift_ddl(child_ddl) == (
            "CREATE TABLE child (a INT NOT NULL, b INT NOT NULL, parent_id INT, x INT, y INT)"
        )

    @pytest.mark.parametrize(
        "sql",
        [
            "SELECT * FROM t WHERE kind = 'PRIMARY KEY'",
            "INSERT INTO t VALUES (1)",
            "DROP TABLE t",
            "CREATE TABLE t2 AS SELECT * FROM t1 WHERE kind = 'PRIMARY KEY'",
            'CREATE TABLE t (id INT, "primary" BOOLEAN)',
            "CREATE TABLE t (id INT PRIMARY KEY",
            "CREATE TABLE t (id INT DEFAULT 'unterminated PRIMARY KEY)",
        ],
    )
    def test_passthrough_and_malformed_fallback(self, sql):
        assert rewrite_redshift_ddl(sql) == sql


class TestRedshiftDDLHookBehavior:
    def test_sqlalchemy_engine_with_redshift_behavior_unenforced_constraints(self):
        base = declarative_base()

        class Parent(base):
            __tablename__ = "parent"
            id = Column(Integer, primary_key=True)
            email = Column(String(100), unique=True)
            name = Column(String(50), nullable=False)

        class Child(base):
            __tablename__ = "child"
            a = Column(Integer, primary_key=True)
            b = Column(Integer, primary_key=True)
            parent_id = Column(Integer, ForeignKey("parent.id"))
            code = Column(String(20))
            __table_args__ = (UniqueConstraint("code", name="uq_child_code"),)

        engine = sa.create_engine("sqlite:///:memory:")
        rs_sqlalchemy.register_redshift_behavior(engine)

        with engine.begin() as conn:
            conn.execute(text("PRAGMA foreign_keys = ON"))
            base.metadata.create_all(conn)

            # Duplicate PK and duplicate UNIQUE succeed.
            conn.execute(
                Parent.__table__.insert().values(id=1, email="a@example.com", name="first")
            )
            conn.execute(
                Parent.__table__.insert().values(id=1, email="a@example.com", name="second")
            )
            assert conn.execute(text("SELECT COUNT(*) FROM parent")).scalar() == 2

            # Duplicate composite PK, duplicate named UNIQUE, and unreferenced FK succeed.
            conn.execute(Child.__table__.insert().values(a=1, b=2, parent_id=999, code="dup"))
            conn.execute(Child.__table__.insert().values(a=1, b=2, parent_id=888, code="dup"))
            assert conn.execute(text("SELECT COUNT(*) FROM child")).scalar() == 2

            # ALTER TABLE ADD constraint acts as a no-op.
            conn.execute(text("ALTER TABLE parent ADD CONSTRAINT pk_parent PRIMARY KEY (id)"))
            conn.execute(text("ALTER TABLE parent ADD CONSTRAINT uq_email UNIQUE (email)"))
            conn.execute(
                text(
                    "ALTER TABLE child ADD CONSTRAINT fk_parent "
                    "FOREIGN KEY (parent_id) REFERENCES parent(id)"
                )
            )

        # NOT NULL on PK column is still enforced.
        with pytest.raises(sqlalchemy.exc.IntegrityError):
            with engine.begin() as conn:
                conn.execute(
                    text("INSERT INTO parent (id, email, name) VALUES (NULL, 'x@y.com', 'ok')")
                )

        # Explicit NOT NULL column is still enforced.
        with pytest.raises(sqlalchemy.exc.IntegrityError):
            with engine.begin() as conn:
                conn.execute(
                    text("INSERT INTO parent (id, email, name) VALUES (2, 'x@y.com', NULL)")
                )

        engine.dispose()

    def test_before_cursor_execute_rewrites_create_and_alter(self):
        stmt, params = rs_sqlalchemy.receive_before_cursor_execute(
            None, None, "CREATE TABLE t (id INT PRIMARY KEY) DISTKEY(id)", {}, None, False
        )
        assert stmt == "CREATE TABLE t (id INT NOT NULL)"
        assert params == {}

        stmt, params = rs_sqlalchemy.receive_before_cursor_execute(
            None, None, "ALTER TABLE t ADD CONSTRAINT pk_t PRIMARY KEY (id)", {}, None, False
        )
        assert stmt == "SELECT 1"
        assert params == {}

    def test_psycopg2_custom_cursor_rewrites_create_and_alter(self, monkeypatch):
        executed = []

        class FakeCursor:
            def execute(self, sql, args=None):
                executed.append((sql, args))
                return sql

        class FakeConnection:
            cursor_factory = None

            def get_dsn_parameters(self):
                return {"host": "localhost", "port": "5532", "dbname": "testdb"}

        fake_psycopg2 = types.ModuleType("psycopg2")
        fake_psycopg2.extensions = types.SimpleNamespace(cursor=FakeCursor)
        monkeypatch.setitem(sys.modules, "psycopg2", fake_psycopg2)

        config = types.SimpleNamespace(host="localhost", port=5532)
        connect = rs_psycopg2.mock_psycopg2_connect(
            config, "testdb", lambda *a, **kw: FakeConnection()
        )
        conn = connect()
        cursor = conn.cursor_factory()

        cursor.execute("CREATE TABLE t (id INT PRIMARY KEY, u INT UNIQUE) DISTKEY(id)")
        cursor.execute("ALTER TABLE t ADD CONSTRAINT fk_t FOREIGN KEY (u) REFERENCES other(id)")
        cursor.execute("ALTER TABLE t ADD COLUMN extra INT NOT NULL")

        assert executed == [
            ("CREATE TABLE t (id INT NOT NULL, u INT)", None),
            ("SELECT 1", None),
            ("ALTER TABLE t ADD COLUMN extra INT NOT NULL", None),
        ]


def _unwrap_fixture(fx):
    if hasattr(fx, "_get_wrapped_function"):
        return fx._get_wrapped_function()
    if hasattr(fx, "__wrapped__"):
        return fx.__wrapped__
    return fx._fixture_function


class TestRedshiftHookRegistrationOrdering:
    def test_provision_sync_registers_hook_before_run_static_actions(self, monkeypatch):
        events = []

        class FakeTrans:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def commit(self):
                pass

        class FakeConn:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def begin(self):
                return FakeTrans()

            def close(self):
                pass

        class FakeEngine:
            def __init__(self, name):
                self.name = name

            def connect(self):
                return FakeConn()

            def dispose(self):
                pass

        template_engine = FakeEngine("template")
        root_engine = FakeEngine("root")

        class FakeCredentials:
            def __init__(self, db):
                self.database = db

            def create_engine(self, **kwargs):
                return template_engine if self.database == "tmpl_db" else root_engine

        class FakeConfig:
            root_database = "dev"

            def credentials(self, db, *, async_=False):
                return FakeCredentials(db)

        class FakeTemplateManager:
            def run_static_actions(self, conn):
                events.append(("run_static_actions", conn))

        monkeypatch.setattr(
            pg_fixture,
            "create_template",
            lambda *a, **kw: ("tmpl_db", FakeTemplateManager()),
        )
        monkeypatch.setattr(pg_fixture, "_produce_clean_database", lambda *a, **kw: "test_db")

        def configure_engine(engine):
            events.append(("configure_engine", engine))

        creds = pg_fixture._provision_sync(
            FakeConfig(),
            {
                "ordered_actions": (),
                "tables": None,
                "createdb_template": "template1",
                "session": None,
                "fixture_id": "tmpl_db",
                "actions_share_transaction": None,
            },
            {},
            fixture="redshift",
            cleanup_databases=False,
            configure_engine=configure_engine,
        )

        assert creds.database == "test_db"
        assert [name for name, _ in events] == ["configure_engine", "run_static_actions"]
        assert events[0][1] is template_engine

    @pytest.mark.asyncio
    async def test_provision_async_registers_hook_before_run_static_actions(self, monkeypatch):
        events = []

        class FakeAsyncTrans:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                pass

            async def commit(self):
                pass

        class FakeAsyncConn:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                pass

            def begin(self):
                return FakeAsyncTrans()

            async def run_sync(self, fn, *args, **kwargs):
                return fn(self, *args, **kwargs)

            async def commit(self):
                pass

            async def close(self):
                pass

        class FakeAsyncEngine:
            def __init__(self, name):
                self.name = name
                self.sync_engine = object()

            def connect(self):
                return FakeAsyncConn()

            def begin(self):
                return FakeAsyncConn()

            async def dispose(self):
                pass

        template_engine = FakeAsyncEngine("template")
        root_engine = FakeAsyncEngine("root")

        class FakeCredentials:
            def __init__(self, db):
                self.database = db

            def create_engine(self, **kwargs):
                return template_engine if self.database == "tmpl_db" else root_engine

        class FakeConfig:
            root_database = "dev"

            def credentials(self, db, *, async_=False):
                return FakeCredentials(db)

        class FakeTemplateManager:
            def run_static_actions(self, conn):
                events.append(("run_static_actions", conn))

        monkeypatch.setattr(
            pg_fixture,
            "create_template",
            lambda *a, **kw: ("tmpl_db", FakeTemplateManager()),
        )
        monkeypatch.setattr(pg_fixture, "_produce_clean_database", lambda *a, **kw: "test_db")

        async def fake_async_retry(fn, retries=None):
            return fn()

        monkeypatch.setattr(pg_fixture, "async_retry", fake_async_retry)

        def configure_engine(engine):
            events.append(("configure_engine", engine))

        creds = await pg_fixture._provision_async(
            FakeConfig(),
            {
                "ordered_actions": (),
                "tables": None,
                "createdb_template": "template1",
                "session": None,
                "fixture_id": "tmpl_db",
                "actions_share_transaction": None,
            },
            {},
            fixture="redshift",
            cleanup_databases=False,
            configure_engine=configure_engine,
        )

        assert creds.database == "test_db"
        assert [name for name, _ in events] == ["configure_engine", "run_static_actions"]
        assert events[0][1] is template_engine.sync_engine

    def test_sync_fixture_registers_hook_before_manage_sync(self, monkeypatch):
        events = []
        fake_engine = object()

        class FakeCredentials:
            database = "test_db"

            def create_engine(self, **kwargs):
                return fake_engine

        class FakeManager:
            def manage_sync(self, engine, credentials=None):
                events.append(("manage_sync", engine))
                yield engine, engine

        def fake_provision_sync(*args, **kwargs):
            events.append(("provision_sync", kwargs.get("configure_engine")))
            return FakeCredentials()

        monkeypatch.setattr(pg_fixture, "_provision_sync", fake_provision_sync)
        monkeypatch.setattr(pg_fixture, "create_fixture_manager", lambda **kw: FakeManager())

        def configure_engine(engine):
            events.append(("configure_engine", engine))

        gen = pg_fixture._sync_fixture(
            object(),
            {
                "ordered_actions": (),
                "tables": None,
                "createdb_template": "template1",
                "session": None,
                "fixture_id": None,
                "actions_share_transaction": None,
            },
            {},
            fixture="redshift",
            cleanup_databases=False,
            configure_engine=configure_engine,
        )
        engine, conn = next(gen)
        gen.close()

        assert engine is fake_engine
        assert conn is fake_engine
        assert [name for name, _ in events] == [
            "provision_sync",
            "configure_engine",
            "manage_sync",
        ]
        assert events[0][1] is configure_engine
        assert events[1][1] is fake_engine
        assert events[2][1] is fake_engine

    @pytest.mark.asyncio
    async def test_async_fixture_registers_hook_before_manage_async(self, monkeypatch):
        events = []
        fake_engine = types.SimpleNamespace(sync_engine=object())

        class FakeCredentials:
            database = "test_db"

            def create_engine(self, **kwargs):
                return fake_engine

        class FakeManager:
            async def manage_async(self, engine, credentials=None):
                events.append(("manage_async", engine))
                yield engine, engine

        async def fake_provision_async(*args, **kwargs):
            events.append(("provision_async", kwargs.get("configure_engine")))
            return FakeCredentials()

        monkeypatch.setattr(pg_fixture, "_provision_async", fake_provision_async)
        monkeypatch.setattr(pg_fixture, "create_fixture_manager", lambda **kw: FakeManager())

        def configure_engine(engine):
            events.append(("configure_engine", engine))

        gen = pg_fixture._async_fixture(
            object(),
            {
                "ordered_actions": (),
                "tables": None,
                "createdb_template": "template1",
                "session": None,
                "fixture_id": None,
                "actions_share_transaction": None,
            },
            {},
            fixture="redshift",
            cleanup_databases=False,
            configure_engine=configure_engine,
        )
        engine, conn = await gen.__anext__()
        await gen.aclose()

        assert engine is fake_engine
        assert conn is fake_engine
        assert [name for name, _ in events] == [
            "provision_async",
            "configure_engine",
            "manage_async",
        ]
        assert events[0][1] is configure_engine
        assert events[1][1] is fake_engine.sync_engine
        assert events[2][1] is fake_engine

    def test_credentials_fixture_forwards_configure_engine(self, monkeypatch):
        captured = []

        def fake_provision_sync(*args, **kwargs):
            captured.append(("sync", kwargs.get("configure_engine")))
            return types.SimpleNamespace(database="db_sync")

        async def fake_provision_async(*args, **kwargs):
            captured.append(("async", kwargs.get("configure_engine")))
            return types.SimpleNamespace(database="db_async")

        monkeypatch.setattr(pg_fixture, "_provision_sync", fake_provision_sync)
        monkeypatch.setattr(pg_fixture, "_provision_async", fake_provision_async)

        hook = mock.Mock()
        sync_gen = pg_fixture._credentials_fixture(
            object(), {}, {}, async_=False, cleanup_databases=False, configure_engine=hook
        )
        assert next(sync_gen).database == "db_sync"
        sync_gen.close()

        async_gen = pg_fixture._credentials_fixture(
            object(), {}, {}, async_=True, cleanup_databases=False, configure_engine=hook
        )
        assert next(async_gen).database == "db_async"
        async_gen.close()

        assert captured == [("sync", hook), ("async", hook)]

    def test_redshift_and_postgres_fixture_wiring(self, monkeypatch):
        calls = []

        def fake_sync_fixture(*args, **kwargs):
            calls.append(
                ("sync", kwargs.get("fixture", "postgres"), kwargs.get("configure_engine"))
            )
            fake_engine = types.SimpleNamespace(url=types.SimpleNamespace(database="db1"))
            yield fake_engine, "conn"

        def fake_credentials_fixture(*args, **kwargs):
            calls.append(
                ("credentials", kwargs.get("fixture", "postgres"), kwargs.get("configure_engine"))
            )
            yield "creds"

        monkeypatch.setattr(rs_fixture, "_sync_fixture", fake_sync_fixture)
        monkeypatch.setattr(rs_fixture, "_credentials_fixture", fake_credentials_fixture)
        monkeypatch.setattr(pg_fixture, "_sync_fixture", fake_sync_fixture)
        monkeypatch.setattr(pg_fixture, "_credentials_fixture", fake_credentials_fixture)
        monkeypatch.setattr(rs_fixture, "use_cleanup_databases", lambda *a, **kw: False)
        monkeypatch.setattr(pg_fixture, "use_cleanup_databases", lambda *a, **kw: False)
        monkeypatch.setattr(rs_fixture, "companion_value", lambda *a, **kw: None)
        monkeypatch.setattr(pg_fixture, "companion_value", lambda *a, **kw: None)

        rs_fx = redshift_fixture()
        pg_fx = postgres_fixture()

        register_spy = mock.Mock(wraps=rs_sqlalchemy.register_redshift_behavior)
        monkeypatch.setattr(rs_sqlalchemy, "register_redshift_behavior", register_spy)

        rs_sync_fn = _unwrap_fixture(rs_fx)
        gen = rs_sync_fn(request=None, pytestconfig=None, pmr_redshift_container=object())
        assert next(gen) == "conn"
        gen.close()
        # register_redshift_behavior is passed to _sync_fixture, not invoked again after yield.
        assert register_spy.call_count == 0

        rs_creds_fn = _unwrap_fixture(rs_fx._pmr_companions.fixtures["credentials"])
        cgen = rs_creds_fn(pytestconfig=None, pmr_redshift_container=object())
        assert next(cgen) == "creds"
        cgen.close()

        pg_sync_fn = _unwrap_fixture(pg_fx)
        pgen = pg_sync_fn(request=None, pytestconfig=None, pmr_postgres_container=object())
        assert next(pgen) == "conn"
        pgen.close()

        pg_creds_fn = _unwrap_fixture(pg_fx._pmr_companions.fixtures["credentials"])
        pcgen = pg_creds_fn(pytestconfig=None, pmr_postgres_container=object())
        assert next(pcgen) == "creds"
        pcgen.close()

        assert calls == [
            ("sync", "redshift", register_spy),
            ("credentials", "redshift", register_spy),
            ("sync", "postgres", None),
            ("credentials", "postgres", None),
        ]

    @pytest.mark.asyncio
    async def test_async_redshift_and_postgres_fixture_wiring(self, monkeypatch):
        calls = []

        async def fake_async_fixture(*args, **kwargs):
            calls.append(
                ("async", kwargs.get("fixture", "postgres"), kwargs.get("configure_engine"))
            )
            fake_engine = types.SimpleNamespace(sync_engine=object())
            yield fake_engine, "async_conn"

        monkeypatch.setattr(rs_fixture, "_async_fixture", fake_async_fixture)
        monkeypatch.setattr(pg_fixture, "_async_fixture", fake_async_fixture)
        monkeypatch.setattr(rs_fixture, "use_cleanup_databases", lambda *a, **kw: False)
        monkeypatch.setattr(pg_fixture, "use_cleanup_databases", lambda *a, **kw: False)
        monkeypatch.setattr(rs_fixture, "companion_value", lambda *a, **kw: None)
        monkeypatch.setattr(pg_fixture, "companion_value", lambda *a, **kw: None)

        rs_fx = redshift_fixture(async_=True)
        pg_fx = postgres_fixture(async_=True)

        register_spy = mock.Mock(wraps=rs_sqlalchemy.register_redshift_behavior)
        monkeypatch.setattr(rs_sqlalchemy, "register_redshift_behavior", register_spy)

        rs_async_fn = _unwrap_fixture(rs_fx)
        agen = rs_async_fn(request=None, pytestconfig=None, pmr_redshift_container=object())
        assert await agen.__anext__() == "async_conn"
        await agen.aclose()
        assert register_spy.call_count == 0

        pg_async_fn = _unwrap_fixture(pg_fx)
        pagen = pg_async_fn(request=None, pytestconfig=None, pmr_postgres_container=object())
        assert await pagen.__anext__() == "async_conn"
        await pagen.aclose()

        assert calls == [
            ("async", "redshift", register_spy),
            ("async", "postgres", None),
        ]


redshift = redshift_fixture()


def test_create_table_with_distkey_and_sortkey(redshift):
    statement = (
        "CREATE TABLE example_distkey_sortkey ("
        " col1 INT,"
        " col2 VARCHAR(20)"
        ") DISTKEY(col1) SORTKEY(col1, col2);"
    )
    with redshift.begin() as conn:
        conn.execute(text(statement))


def test_create_table_with_diststyle(redshift):
    statement = "CREATE TABLE example_diststyle (col1 INT) DISTSTYLE ALL;"
    with redshift.begin() as conn:
        conn.execute(text(statement))


def test_create_table_with_distkey_via_psycopg2(redshift):
    psycopg2 = pytest.importorskip("psycopg2")
    config = redshift.pmr_credentials.as_psycopg2_kwargs()
    with psycopg2.connect(**config) as conn:
        with conn.cursor() as cursor:
            cursor.execute("CREATE TABLE example_distkey_psycopg2 (col1 INT) DISTKEY(col1);")
