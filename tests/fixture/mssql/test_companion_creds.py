import pytest
from sqlalchemy import text

from pytest_mock_resources import mssql_fixture

mssql = mssql_fixture()


def current_database(engine, statement):
    with engine.connect() as conn:
        return conn.execute(text(statement)).scalar()


@pytest.mark.mssql
def test_mssql_credentials_describe_the_database_of_the_fixture(mssql, mssql_credentials):
    assert mssql_credentials.database == current_database(mssql, "SELECT DB_NAME()")
