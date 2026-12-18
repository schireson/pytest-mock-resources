import pytest

from pytest_mock_resources import redshift_fixture
from sqlalchemy import text

redshift = redshift_fixture()


def current_database(engine, statement):
    with engine.connect() as conn:
        return conn.execute(text(statement)).scalar()


@pytest.mark.redshift
def test_redshift_credentials_describe_the_database_of_the_fixture(redshift, redshift_credentials):
    assert redshift_credentials.database == current_database(redshift, "SELECT current_database()")
