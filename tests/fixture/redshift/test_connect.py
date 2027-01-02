from sqlalchemy import text

from pytest_mock_resources import redshift_fixture

redshift = redshift_fixture()


def test_basic_redshift_fixture(redshift):
    with redshift.connect() as conn:
        conn.execute(text("select 1"))
