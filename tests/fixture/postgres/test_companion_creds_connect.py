from sqlalchemy import text

from pytest_mock_resources import postgres_fixture

pg = postgres_fixture()


def current_database(engine, statement):
    with engine.connect() as conn:
        return conn.execute(text(statement)).scalar()


def test_postgres_credentials_connect_to_the_same_database(pg, pg_credentials):
    with pg.begin() as conn:
        conn.execute(text("CREATE TABLE thing (id INT)"))
        conn.execute(text("INSERT INTO thing VALUES (1)"))

    engine = pg_credentials.create_engine()
    try:
        assert current_database(engine, "SELECT id FROM thing") == 1
    finally:
        engine.dispose()
