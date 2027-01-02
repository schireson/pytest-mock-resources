from sqlalchemy import text

from pytest_mock_resources import postgres_fixture

pg = postgres_fixture()
pg_2 = postgres_fixture()


def current_database(engine, statement):
    with engine.connect() as conn:
        return conn.execute(text(statement)).scalar()


def test_each_postgres_fixture_has_its_own_credentials(pg, pg_2, pg_credentials, pg_2_credentials):
    assert pg_credentials.database != pg_2_credentials.database
    assert pg_2_credentials.database == current_database(pg_2, "SELECT current_database()")
