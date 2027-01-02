from sqlalchemy import text

from pytest_mock_resources import mssql_fixture

mssql = mssql_fixture(engine_kwargs={"isolation_level": "AUTOCOMMIT"})


def test_mssql_fixture_accepts_an_autocommit_engine(mssql):
    with mssql.connect() as conn:
        result = conn.execute(text("SELECT 1")).scalar()

    assert result == 1
