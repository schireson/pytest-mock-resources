from sqlalchemy import text

from pytest_mock_resources import mssql_fixture

mssql = mssql_fixture()
mssql_2 = mssql_fixture()


def test_two_mssql_fixtures_in_one_test_are_connected_to_different_databases(mssql, mssql_2):
    with mssql.connect() as conn:
        database_name = conn.execute(text("SELECT DB_NAME()")).scalar()
    with mssql_2.connect() as conn:
        database_name_2 = conn.execute(text("SELECT DB_NAME()")).scalar()

    assert database_name != database_name_2
