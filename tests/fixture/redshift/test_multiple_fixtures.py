from sqlalchemy import text

from pytest_mock_resources import redshift_fixture

redshift = redshift_fixture()
redshift_2 = redshift_fixture()
redshift_3 = redshift_fixture()


def test_multiple_redshift_fixture(redshift_2, redshift_3, redshift):
    with redshift_2.connect() as conn:
        conn.execute(text("select 1"))
    with redshift_3.connect() as conn:
        conn.execute(text("select 1"))
    with redshift.connect() as conn:
        conn.execute(text("select 1"))
