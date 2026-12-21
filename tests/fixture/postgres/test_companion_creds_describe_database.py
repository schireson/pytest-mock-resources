from sqlalchemy import text

from pytest_mock_resources import postgres_fixture
from pytest_mock_resources.creds import Credentials

pg = postgres_fixture()


def current_database(engine, statement):
    with engine.connect() as conn:
        return conn.execute(text(statement)).scalar()


def test_postgres_credentials_describe_the_database_of_the_fixture(pg, pg_credentials):
    assert isinstance(pg_credentials, Credentials)
    assert pg_credentials.database == current_database(pg, "SELECT current_database()")
    assert pg_credentials == Credentials.from_connection(pg)
