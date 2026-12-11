import dataclasses
from dataclasses import dataclass
from importlib.metadata import Distribution
from types import SimpleNamespace
from typing import Any

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from pytest_mock_resources import (
    Credentials,
    MongoConfig,
    MssqlConfig,
    MysqlConfig,
    PostgresConfig,
    RedisConfig,
    RedshiftConfig,
    sqlite_fixture,
)
from pytest_mock_resources.fixture.redis.config import RedisCredentials
from pytest_mock_resources.sqlalchemy import attach_credentials
from tests import is_at_least_sqlalchemy2


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    for name in ("CI", "PYTEST_MOCK_RESOURCES_HOST"):
        monkeypatch.delenv(name, raising=False)


class Test_credentials_from_config:
    def test_postgres(self):
        config = PostgresConfig(
            drivername="postgresql+psycopg2", host="somehost", port=1234
        ).resolve()

        credentials = config.credentials("some_database")
        assert credentials == Credentials(
            drivername="postgresql+psycopg2",
            host="somehost",
            port=1234,
            database="some_database",
            username="user",
            password="password",
        )

    def test_postgres_async_uses_the_configured_driver(self):
        config = PostgresConfig(drivername="postgresql+asyncpg").resolve()
        assert config.credentials("db", async_=True).drivername == "postgresql+asyncpg"

    def test_postgres_async_selects_the_async_dialect_of_psycopg(self):
        # `postgresql+psycopg` is a sync dialect, which would produce a sync engine.
        config = PostgresConfig(drivername="postgresql+psycopg").resolve()
        assert config.credentials("db").drivername == "postgresql+psycopg"
        assert config.credentials("db", async_=True).drivername == "postgresql+psycopg_async"

    @pytest.mark.skipif(not is_at_least_sqlalchemy2, reason="psycopg 3 needs sqlalchemy 2")
    def test_the_async_dialect_name_of_psycopg_is_one_sqlalchemy_resolves(self):
        credentials = (
            PostgresConfig(drivername="postgresql+psycopg").resolve().credentials("db", async_=True)
        )
        assert credentials.as_sqlalchemy_url().get_dialect().is_async

    def test_postgres_async_detects_the_async_dialect_of_psycopg(self, monkeypatch):
        discover = Distribution.discover
        monkeypatch.setattr(
            Distribution,
            "discover",
            lambda **kw: iter([object()]) if kw.get("name") == "psycopg" else discover(**kw),
        )
        monkeypatch.setattr(Distribution, "from_name", lambda name: SimpleNamespace(version="2.0"))
        config = PostgresConfig().resolve()
        assert config.credentials("db", async_=True).drivername == "postgresql+psycopg_async"

    def test_postgres_detects_the_driver(self):
        # Which one depends on what is installed, but it is always a postgres driver.
        assert PostgresConfig().resolve().credentials("db").drivername.startswith("postgresql+")

    def test_redshift(self):
        config = RedshiftConfig(drivername="postgresql+psycopg2").resolve()
        assert config.credentials("db").database == "db"

    @pytest.mark.parametrize(
        "config_cls,drivername",
        [(MysqlConfig, "mysql+pymysql"), (MssqlConfig, "mssql+pymssql")],
    )
    def test_the_driver_of_other_relational_resources(self, config_cls, drivername):
        credentials = config_cls().resolve().credentials("db")
        assert credentials.drivername == drivername
        assert credentials.database == "db"

    def test_the_driver_can_be_configured(self):
        config = MysqlConfig(drivername="mysql+mysqldb").resolve()
        assert config.credentials("db").drivername == "mysql+mysqldb"

    def test_mongo(self):
        config = MongoConfig(host="somehost", port=1234).resolve()

        credentials = config.credentials("db", username="user", password="pass")
        assert credentials.as_mongo_kwargs() == {
            "host": "somehost",
            "port": 1234,
            "username": "user",
            "password": "pass",
            "authSource": "db",
        }

    def test_redis(self):
        config = RedisConfig(host="somehost", port=1234).resolve()

        credentials = config.credentials(3)
        assert credentials.as_redis_kwargs() == {
            "host": "somehost",
            "port": 1234,
            "db": 3,
            "username": None,
            "password": None,
        }

    def test_the_password_is_not_in_the_repr(self):
        credentials = PostgresConfig(drivername="postgresql+psycopg2").resolve().credentials("db")
        assert "password" not in repr(credentials)

        assert "secret" not in repr(MongoConfig().resolve().credentials("db", password="secret"))


class Test_as_psycopg2_kwargs:
    def test_it_renames_the_fields(self):
        credentials = Credentials("d", "h", 1, "db", "user", "pass")
        assert credentials.as_psycopg2_kwargs() == {
            "host": "h",
            "port": 1,
            "user": "user",
            "password": "pass",
            "dbname": "db",
        }


class Test_as_url:
    def test_it_renders_the_url(self):
        credentials = Credentials("postgresql+psycopg2", "h", 1, "db", "user", "pass")
        assert credentials.as_url() == "postgresql+psycopg2://user:pass@h:1/db"

    def test_it_is_a_sqlalchemy_url(self):
        credentials = Credentials("postgresql+psycopg2", "h", 1, "db", "user", "pass")
        assert credentials.as_sqlalchemy_url().database == "db"


@dataclass
class FakeAsyncEngine:
    """Has what is needed of an `AsyncEngine` to derive credentials, without needing a driver."""

    sync_engine: Any


@dataclass
class FakeAsyncSession:
    sync_session: Any


class Test_from_connection:
    @pytest.fixture
    def database(self, tmp_path):
        return str(tmp_path / "some_database.db")

    @pytest.fixture
    def engine(self, database):
        engine = create_engine(f"sqlite:///{database}")
        yield engine
        engine.dispose()

    def test_engine(self, engine, database):
        credentials = Credentials.from_connection(engine)
        assert credentials == Credentials("sqlite", None, None, database, None, None)

    def test_connection(self, engine, database):
        with engine.connect() as connection:
            assert Credentials.from_connection(connection).database == database

    def test_session(self, engine, database):
        session = Session(engine)
        try:
            assert Credentials.from_connection(session).database == database
        finally:
            session.close()

    def test_async_engine(self, engine, database):
        credentials = Credentials.from_connection(FakeAsyncEngine(engine))
        assert credentials.database == database

    def test_async_session(self, engine, database):
        session = Session(engine)
        try:
            credentials = Credentials.from_connection(FakeAsyncSession(session))
        finally:
            session.close()
        assert credentials.database == database


class Test_attach_credentials:
    def test_given_credentials_are_attached(self):
        engine = create_engine("sqlite://")
        credentials = Credentials("sqlite", None, None, "given", None, None)

        try:
            attach_credentials(engine, credentials)
            assert engine.pmr_credentials is credentials
        finally:
            engine.dispose()

    def test_credentials_are_derived_when_not_given(self, tmp_path):
        database = str(tmp_path / "derived.db")
        engine = create_engine(f"sqlite:///{database}")

        try:
            attach_credentials(engine)
            assert engine.pmr_credentials.database == database
        finally:
            engine.dispose()


sqlite = sqlite_fixture()


def test_the_sqlite_fixture_credentials_are_derived_from_its_engine(sqlite):
    assert sqlite.pmr_credentials == Credentials.from_connection(sqlite)
    assert sqlite.pmr_credentials.drivername.startswith("sqlite")


def test_redis_credentials_from_client():
    @dataclass
    class Pool:
        connection_kwargs: Any

    @dataclass
    class Client:
        connection_pool: Pool

    client = Client(Pool({"host": "h", "port": 1, "db": 2, "username": "u", "password": "p"}))
    assert RedisCredentials.from_client(client) == RedisCredentials("h", 1, 2, "u", "p")


class Test_create_engine:
    credentials = Credentials("sqlite", None, None, ":memory:", None, None)

    def test_it_connects_to_the_database(self):
        engine = self.credentials.create_engine()
        try:
            with engine.connect() as conn:
                assert conn.execute(text("SELECT 1")).scalar() == 1
        finally:
            engine.dispose()

    def test_it_passes_along_engine_kwargs(self):
        engine = self.credentials.create_engine(execution_options={"some_option": "some value"})
        try:
            assert engine.get_execution_options()["some_option"] == "some value"
        finally:
            engine.dispose()

    @pytest.mark.parametrize("autocommit, expected", [(True, 1), (False, 0)])
    def test_autocommit_commits_without_a_transaction(self, tmp_path, autocommit, expected):
        credentials = dataclasses.replace(self.credentials, database=str(tmp_path / "pmr.db"))

        engine = credentials.create_engine(autocommit=autocommit)
        other_engine = credentials.create_engine()
        try:
            with other_engine.begin() as conn:
                conn.execute(text("CREATE TABLE thing (id INT)"))

            # An explicit transaction, because older sqlalchemy versions autocommit bare DML.
            with engine.connect() as conn:
                transaction = conn.begin()
                conn.execute(text("INSERT INTO thing VALUES (1)"))

                with other_engine.connect() as other_conn:
                    count = other_conn.execute(text("SELECT COUNT(*) FROM thing")).scalar()
                transaction.rollback()

            assert count == expected
        finally:
            engine.dispose()
            other_engine.dispose()

    def test_an_async_driver_creates_an_async_engine(self):
        pytest.importorskip("aiosqlite")
        from sqlalchemy.ext.asyncio import AsyncEngine

        engine = dataclasses.replace(
            self.credentials, drivername="sqlite+aiosqlite"
        ).create_engine()
        assert isinstance(engine, AsyncEngine)
