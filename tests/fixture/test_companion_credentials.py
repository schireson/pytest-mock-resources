import pytest
from sqlalchemy import text

from pytest_mock_resources import (
    mssql_fixture,
    mysql_fixture,
    postgres_fixture,
    redshift_fixture,
    Statements,
)
from pytest_mock_resources.creds import Credentials
from tests import skip_if_not_sqlalchemy2

postgres = postgres_fixture()
postgres_2 = postgres_fixture()
redshift = redshift_fixture()
mysql = mysql_fixture()
mssql = mssql_fixture()


def current_database(engine, statement):
    with engine.connect() as conn:
        return conn.execute(text(statement)).scalar()


@pytest.mark.postgres
def test_postgres_credentials_describe_the_database_of_the_fixture(postgres, postgres_credentials):
    assert isinstance(postgres_credentials, Credentials)
    assert postgres_credentials.database == current_database(postgres, "SELECT current_database()")
    assert postgres_credentials == Credentials.from_connection(postgres)


@pytest.mark.postgres
def test_postgres_credentials_connect_to_the_same_database(postgres, postgres_credentials):
    with postgres.begin() as conn:
        conn.execute(text("CREATE TABLE thing (id INT)"))
        conn.execute(text("INSERT INTO thing VALUES (1)"))

    engine = postgres_credentials.create_engine()
    try:
        assert current_database(engine, "SELECT id FROM thing") == 1
    finally:
        engine.dispose()


@pytest.mark.postgres
def test_each_postgres_fixture_has_its_own_credentials(
    postgres, postgres_2, postgres_credentials, postgres_2_credentials
):
    assert postgres_credentials.database != postgres_2_credentials.database
    assert postgres_2_credentials.database == current_database(
        postgres_2, "SELECT current_database()"
    )


postgres_temp_table = postgres_fixture(
    Statements("CREATE TEMP TABLE scratch AS SELECT 1 AS id"),
    actions_share_transaction=True,
)


@pytest.mark.postgres
def test_actions_still_share_the_transaction_with_the_fixture(
    postgres_temp_table, postgres_temp_table_credentials
):
    with postgres_temp_table.begin() as conn:
        assert conn.execute(text("SELECT id FROM scratch")).scalar() == 1


postgres_async = postgres_fixture(async_=True)


@pytest.mark.postgres
@pytest.mark.asyncio
@skip_if_not_sqlalchemy2
async def test_async_postgres_credentials_describe_the_database_of_the_fixture(
    postgres_async, postgres_async_credentials
):
    async with postgres_async.connect() as conn:
        database = (await conn.execute(text("SELECT current_database()"))).scalar()

    assert postgres_async_credentials.database == database
    assert postgres_async_credentials == Credentials.from_connection(postgres_async)


@pytest.mark.redshift
def test_redshift_credentials_describe_the_database_of_the_fixture(redshift, redshift_credentials):
    assert redshift_credentials.database == current_database(redshift, "SELECT current_database()")


@pytest.mark.mysql
def test_mysql_credentials_describe_the_database_of_the_fixture(mysql, mysql_credentials):
    assert mysql_credentials.database == current_database(mysql, "SELECT DATABASE()")


@pytest.mark.mssql
def test_mssql_credentials_describe_the_database_of_the_fixture(mssql, mssql_credentials):
    assert mssql_credentials.database == current_database(mssql, "SELECT DB_NAME()")
