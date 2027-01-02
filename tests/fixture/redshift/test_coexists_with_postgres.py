from sqlalchemy import text

from pytest_mock_resources import postgres_fixture, redshift_fixture

postgres = postgres_fixture()
postgres_2 = postgres_fixture()
redshift = redshift_fixture()
redshift_2 = redshift_fixture()
redshift_3 = redshift_fixture()


def test_basic_postgres_and_redshift_fixture(postgres, redshift):
    with postgres.connect() as conn:
        conn.execute(text("select 1"))

    with redshift.connect() as conn:
        conn.execute(text("select 1"))


def test_multiple_postgres_and_redshift_fixture(
    postgres_2, postgres, redshift_2, redshift_3, redshift
):
    with postgres_2.connect() as conn:
        conn.execute(text("select 1"))
    with postgres.connect() as conn:
        conn.execute(text("select 1"))
    with redshift_2.connect() as conn:
        conn.execute(text("select 1"))
    with redshift_3.connect() as conn:
        conn.execute(text("select 1"))
    with redshift.connect() as conn:
        conn.execute(text("select 1"))
