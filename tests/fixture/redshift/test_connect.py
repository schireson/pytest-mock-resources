from pytest_mock_resources import redshift_fixture
from sqlalchemy import text

redshift = redshift_fixture()


def test_basic_redshift_fixture(redshift):
    with redshift.connect() as conn:
        conn.execute(text("select 1"))
