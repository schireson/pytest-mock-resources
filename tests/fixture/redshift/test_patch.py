import pytest
import sqlalchemy.exc
from sqlalchemy import Column, ForeignKey, Integer, String, text, UniqueConstraint

from pytest_mock_resources import postgres_fixture, redshift_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base
from tests import skip_if_not_sqlalchemy2, skip_if_sqlalchemy2
from tests.fixture.redshift.utils import (
    copy_fn_to_test_create_engine_patch,
    copy_fn_to_test_psycopg2_connect_patch,
    copy_fn_to_test_psycopg2_connect_patch_as_context_manager,
    COPY_TEMPLATE,
    setup_table_and_bucket,
    unload_fn_to_test_create_engine_patch,
    unload_fn_to_test_psycopg2_connect_patch,
    unload_fn_to_test_psycopg2_connect_patch_as_context_manager,
)

redshift = redshift_fixture()
postgres = postgres_fixture()


def test_copy(redshift):
    copy_fn_to_test_create_engine_patch(redshift)


def test_unload(redshift):
    unload_fn_to_test_create_engine_patch(redshift)


def test_copy_with_psycopg2(redshift):
    config = redshift.pmr_credentials.as_psycopg2_kwargs()
    copy_fn_to_test_psycopg2_connect_patch(config)


def test_copy_with_psycopg2_as_context_manager(redshift):
    config = redshift.pmr_credentials.as_psycopg2_kwargs()
    copy_fn_to_test_psycopg2_connect_patch_as_context_manager(config)


def test_unload_with_psycopg2(redshift):
    config = redshift.pmr_credentials.as_psycopg2_kwargs()
    unload_fn_to_test_psycopg2_connect_patch(config)


def test_unload_with_psycopg2_as_context_manager(redshift):
    config = redshift.pmr_credentials.as_psycopg2_kwargs()
    unload_fn_to_test_psycopg2_connect_patch_as_context_manager(config)


def test_tightly_scoped_patch(redshift, postgres):
    """Assert psycopg2's patch is tightly scoped

    Redshift combined with a 2nd non-redshift fixture in the same test should not
    add redshift-specific features to the other engine.
    """
    import moto

    copy_command = text(
        COPY_TEMPLATE.format(
            COMMAND="COPY",
            LOCATION="s3://mybucket/file.csv",
            COLUMNS="",
            FROM="from",
            CREDENTIALS="credentials",
            OPTIONAL_ARGS="",
        )
    )
    with moto.mock_s3():
        setup_table_and_bucket(redshift)
        setup_table_and_bucket(postgres, create_bucket=False)
        with redshift.begin() as conn:
            conn.execute(copy_command)

        with pytest.raises(sqlalchemy.exc.ProgrammingError) as e:
            with postgres.begin() as conn:
                conn.execute(copy_command)

        assert 'syntax error at or near "credentials"' in str(e.value)


redshift_engine = redshift_fixture(session=False)
redshift_session = redshift_fixture(session=True)
async_redshift_engine = redshift_fixture(session=False, async_=True)
async_redshift_session = redshift_fixture(session=True, async_=True)


@skip_if_sqlalchemy2
def test_event_listener_registration_engine(redshift_engine):
    with redshift_engine.connect() as conn:
        result = conn.execute("select 1; select 1").scalar()

    result = redshift_engine.execute("select 1; select 1").scalar()
    assert result == 1


@skip_if_sqlalchemy2
def test_event_listener_registration_session(redshift_session):
    result = redshift_session.execute("select 1; select 1").scalar()
    assert result == 1


def test_event_listener_registration_text(redshift_session):
    result = redshift_session.execute(text("select 1; select 1")).scalar()
    assert result == 1


@skip_if_not_sqlalchemy2
@pytest.mark.asyncio
async def test_event_listener_registration_async_engine(async_redshift_engine):
    async with async_redshift_engine.connect() as conn:
        result = await conn.execute(text("select 1"))
    value = result.scalar()
    assert value == 1


@skip_if_not_sqlalchemy2
@pytest.mark.asyncio
async def test_event_listener_registration_async_session(async_redshift_session):
    result = await async_redshift_session.execute(text("select 1"))
    value = result.scalar()
    assert value == 1


ConstraintBase = declarative_base()


class ConstraintParent(ConstraintBase):
    __tablename__ = "constraint_parent"

    id = Column(Integer, primary_key=True)
    email = Column(String(100), unique=True)
    name = Column(String(50), nullable=False)


class ConstraintChild(ConstraintBase):
    __tablename__ = "constraint_child"

    id1 = Column(Integer, primary_key=True)
    id2 = Column(Integer, primary_key=True)
    parent_id = Column(Integer, ForeignKey("constraint_parent.id"))
    code = Column(String(20))

    __table_args__ = (UniqueConstraint("code", name="uq_constraint_child_code"),)


redshift_constraints = redshift_fixture(ConstraintBase)
redshift_constraints_no_template = redshift_fixture(ConstraintBase, template_database=False)
postgres_constraints = postgres_fixture(ConstraintBase)


def _assert_unenforced_constraints(engine):
    with engine.begin() as conn:
        # Duplicate primary key and duplicate unique value succeed.
        conn.execute(
            ConstraintParent.__table__.insert().values(
                id=1, email="dup@example.com", name="first"
            )
        )
        conn.execute(
            ConstraintParent.__table__.insert().values(
                id=1, email="dup@example.com", name="second"
            )
        )
        assert conn.execute(text("SELECT COUNT(*) FROM constraint_parent")).scalar() == 2

        # Duplicate composite primary key, duplicate unique, and unreferenced foreign key succeed.
        conn.execute(
            ConstraintChild.__table__.insert().values(
                id1=10, id2=20, parent_id=99999, code="same"
            )
        )
        conn.execute(
            ConstraintChild.__table__.insert().values(
                id1=10, id2=20, parent_id=88888, code="same"
            )
        )
        assert conn.execute(text("SELECT COUNT(*) FROM constraint_child")).scalar() == 2

    # NOT NULL on primary key column is still enforced.
    with pytest.raises(sqlalchemy.exc.IntegrityError):
        with engine.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO constraint_parent (id, email, name) "
                    "VALUES (NULL, 'a@example.com', 'ok')"
                )
            )

    # Explicit NOT NULL column is still enforced.
    with pytest.raises(sqlalchemy.exc.IntegrityError):
        with engine.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO constraint_parent (id, email, name) "
                    "VALUES (2, 'b@example.com', NULL)"
                )
            )


def test_redshift_metadata_does_not_enforce_pk_fk_or_unique(redshift_constraints):
    _assert_unenforced_constraints(redshift_constraints)


def test_redshift_metadata_no_template_does_not_enforce_constraints(
    redshift_constraints_no_template,
):
    _assert_unenforced_constraints(redshift_constraints_no_template)


def test_redshift_raw_sql_and_alter_table_constraints(redshift):
    with redshift.begin() as conn:
        conn.execute(
            text(
                "CREATE TABLE raw_parent ("
                " id INT PRIMARY KEY,"
                " email VARCHAR(100) UNIQUE,"
                " label VARCHAR(50) NOT NULL"
                ") DISTKEY(id) SORTKEY(id);"
            )
        )
        conn.execute(
            text(
                "CREATE TABLE raw_child ("
                " a INT,"
                " b INT,"
                " parent_id INT REFERENCES raw_parent(id),"
                " PRIMARY KEY (a, b)"
                ");"
            )
        )
        conn.execute(text("ALTER TABLE raw_parent ADD CONSTRAINT pk_raw PRIMARY KEY (id);"))
        conn.execute(text("ALTER TABLE raw_parent ADD CONSTRAINT uq_raw UNIQUE (email);"))
        conn.execute(
            text(
                "ALTER TABLE raw_child ADD CONSTRAINT fk_raw "
                "FOREIGN KEY (parent_id) REFERENCES raw_parent(id);"
            )
        )

        # Duplicate PK, duplicate UNIQUE, and unreferenced FK all succeed.
        conn.execute(
            text("INSERT INTO raw_parent (id, email, label) VALUES (1, 'x@y.com', 'a')")
        )
        conn.execute(
            text("INSERT INTO raw_parent (id, email, label) VALUES (1, 'x@y.com', 'b')")
        )
        conn.execute(text("INSERT INTO raw_child (a, b, parent_id) VALUES (1, 2, 999)"))
        conn.execute(text("INSERT INTO raw_child (a, b, parent_id) VALUES (1, 2, 888)"))

    with pytest.raises(sqlalchemy.exc.IntegrityError):
        with redshift.begin() as conn:
            conn.execute(
                text("INSERT INTO raw_parent (id, email, label) VALUES (NULL, 'z@y.com', 'c')")
            )


def test_redshift_constraints_via_psycopg2(redshift):
    psycopg2 = pytest.importorskip("psycopg2")
    config = redshift.pmr_credentials.as_psycopg2_kwargs()
    with psycopg2.connect(**config) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "CREATE TABLE pg2_t (id INT PRIMARY KEY, email VARCHAR(50) UNIQUE, "
                "parent_id INT REFERENCES missing_table(id));"
            )
            cursor.execute("ALTER TABLE pg2_t ADD CONSTRAINT pk_pg2 PRIMARY KEY (id);")
            cursor.execute("INSERT INTO pg2_t VALUES (1, 'a@b.com', 999);")
            cursor.execute("INSERT INTO pg2_t VALUES (1, 'a@b.com', 888);")
            cursor.execute("SELECT COUNT(*) FROM pg2_t;")
            assert cursor.fetchone()[0] == 2


def test_postgres_still_enforces_constraints(postgres_constraints):
    with postgres_constraints.begin() as conn:
        conn.execute(
            ConstraintParent.__table__.insert().values(id=1, email="a@example.com", name="first")
        )

    with pytest.raises(sqlalchemy.exc.IntegrityError):
        with postgres_constraints.begin() as conn:
            conn.execute(
                ConstraintParent.__table__.insert().values(
                    id=1, email="b@example.com", name="dup_pk"
                )
            )

    with pytest.raises(sqlalchemy.exc.IntegrityError):
        with postgres_constraints.begin() as conn:
            conn.execute(
                ConstraintParent.__table__.insert().values(
                    id=2, email="a@example.com", name="dup_unique"
                )
            )

    with pytest.raises(sqlalchemy.exc.IntegrityError):
        with postgres_constraints.begin() as conn:
            conn.execute(
                ConstraintChild.__table__.insert().values(
                    id1=1, id2=2, parent_id=99999, code="bad_fk"
                )
            )
