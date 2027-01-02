from sqlalchemy import text

from pytest_mock_resources import postgres_fixture

pg = postgres_fixture()
pg_2 = postgres_fixture()


def test_multiple_postgres_fixtures(pg_2, pg):
    with pg_2.connect() as conn:
        conn.execute(text("select 1"))
    with pg.connect() as conn:
        conn.execute(text("select 1"))
