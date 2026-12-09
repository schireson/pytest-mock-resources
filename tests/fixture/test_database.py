import pytest
from sqlalchemy import create_engine, text

from pytest_mock_resources import (
    create_mysql_fixture,
    create_postgres_fixture,
    create_redshift_fixture,
    create_sqlite_fixture,
)
from pytest_mock_resources.sqlalchemy import compat as sa_compat
from pytest_mock_resources.sqlalchemy import EngineManager
from pytest_mock_resources.sqlalchemy.compat import DeclarativeMeta
from tests import skip_if_not_sqlalchemy2

sqlite = create_sqlite_fixture()
postgres = create_postgres_fixture()
redshift = create_redshift_fixture()
mysql = create_mysql_fixture()


def test_basic_sqlite_fixture(sqlite):
    with sqlite.connect() as conn:
        conn.execute(text("select 1"))


def test_basic_postgres_fixture(postgres):
    with postgres.connect() as conn:
        conn.execute(text("select 1"))


def test_basic_redshift_fixture(redshift):
    with redshift.connect() as conn:
        conn.execute(text("select 1"))


def test_basic_postgres_and_redshift_fixture(postgres, redshift):
    with postgres.connect() as conn:
        conn.execute(text("select 1"))

    with redshift.connect() as conn:
        conn.execute(text("select 1"))


def test_basic_mysql_fixture(mysql):
    with mysql.connect() as conn:
        conn.execute(text("select 1"))


redshift_2 = create_redshift_fixture()
redshift_3 = create_redshift_fixture()
postgres_2 = create_postgres_fixture()
mysql_2 = create_mysql_fixture()


def test_multiple_postgres_and_redshift_fixture(
    postgres_2, postgres, redshift_2, redshift_3, redshift
):
    with postgres_2.connect() as conn:
        conn.execute(text("select 1"))
    with postgres.connect() as conn:
        conn.execute(text("select 1"))
    with redshift_2.connect() as conn:
        conn.execute(text("select 1"))
    with redshift_3.connect() as conn:
        conn.execute(text("select 1"))
    with redshift.connect() as conn:
        conn.execute(text("select 1"))


def test_multiple_mysql_fixture(mysql_2, mysql):
    with mysql.connect() as conn:
        conn.execute(text("select 1"))
    with mysql_2.connect() as conn:
        conn.execute(text("select 1"))


postgres_3 = create_postgres_fixture()


def test_create_custom_connection(postgres_3):
    creds = postgres_3.pmr_credentials
    engine = create_engine(
        "{drivername}://{username}:{password}@{host}:{port}/{database}?sslmode=disable".format(
            drivername=creds.drivername,
            database=creds.database,
            username=creds.username,
            password=creds.password,
            host=creds.host,
            port=creds.port,
        ),
        isolation_level="AUTOCOMMIT",
    )

    with engine.connect() as conn:
        conn.execute(text("select 1"))
    engine.dispose()


def test_create_custom_connection_from_dict(postgres_3):
    engine = create_engine(
        "{drivername}://{username}:{password}@{host}:{port}/{database}?sslmode=disable".format(
            **dict(postgres_3.pmr_credentials)
        ),
        isolation_level="AUTOCOMMIT",
    )

    with engine.connect() as conn:
        conn.execute(text("select 1"))
    engine.dispose()


def test_create_custom_connection_url(postgres_3):
    url = sa_compat.URL(**postgres_3.pmr_credentials.as_sqlalchemy_url_kwargs())
    engine = create_engine(url, isolation_level="AUTOCOMMIT")
    with engine.connect() as conn:
        conn.execute(text("select 1"))
    engine.dispose()


def test_bad_actions(postgres):
    with pytest.raises(ValueError) as e:
        EngineManager.create(dynamic_actions=["random_string"], fixture="postgres")

    declarative_meta = f"{DeclarativeMeta.__module__}.{DeclarativeMeta.__name__}"
    assert (
        "`random_string` invalid: create_postgres_fixture function accepts "
        f"`{declarative_meta}`, `collections.abc.Callable`, "
        "`sqlalchemy.sql.schema.MetaData`, or `AbstractAction` subclasses as inputs."
        in str(e.value)
    )


postgres_async = create_postgres_fixture(async_=True)


@pytest.mark.asyncio
@skip_if_not_sqlalchemy2
async def test_basic_postgres_fixture_async(postgres_async):
    async with postgres_async.connect() as conn:
        await conn.execute(text("select 1"))


@skip_if_not_sqlalchemy2
def test_engine_reuse(postgres_async, event_loop):
    async def execute(async_engine):
        async with async_engine.connect() as conn:
            await conn.execute(text("select 1"))

    event_loop.run_until_complete(execute(postgres_async))
