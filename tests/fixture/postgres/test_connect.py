from sqlalchemy import text

from pytest_mock_resources import postgres_fixture

pg = postgres_fixture()


def test_basic_postgres_fixture(pg):
    with pg.connect() as conn:
        conn.execute(text("select 1"))
