import psycopg2
import sqlalchemy

from pytest_mock_resources import Credentials, postgres_fixture


def count_with_psycopg2(**config):
    conn = psycopg2.connect(**config)
    with conn, conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM widget")
        return cursor.fetchone()[0]


def count_with_sqlalchemy(url):
    engine = sqlalchemy.create_engine(url)
    try:
        with engine.connect() as conn:
            return conn.execute(sqlalchemy.text("SELECT COUNT(*) FROM widget")).scalar()
    finally:
        engine.dispose()


postgres = postgres_fixture()


def create_widgets(engine):
    with engine.begin() as conn:
        conn.execute(sqlalchemy.text("CREATE TABLE widget (id INTEGER)"))
        conn.execute(sqlalchemy.text("INSERT INTO widget VALUES (1), (2)"))


def test_with_the_credentials_fixture(postgres, postgres_credentials):
    create_widgets(postgres)

    assert count_with_psycopg2(**postgres_credentials.as_psycopg2_kwargs()) == 2
    assert count_with_sqlalchemy(postgres_credentials.as_url()) == 2


def test_with_credentials_derived_from_the_engine(postgres):
    create_widgets(postgres)
    credentials = Credentials.from_connection(postgres)

    assert count_with_sqlalchemy(credentials.as_url()) == 2
