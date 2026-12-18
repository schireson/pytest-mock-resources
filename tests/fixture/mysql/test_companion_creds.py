import pytest

from pytest_mock_resources import mysql_fixture
from sqlalchemy import text

mysql = mysql_fixture()


def current_database(engine, statement):
    with engine.connect() as conn:
        return conn.execute(text(statement)).scalar()


@pytest.mark.mysql
def test_mysql_credentials_describe_the_database_of_the_fixture(mysql, mysql_credentials):
    assert mysql_credentials.database == current_database(mysql, "SELECT DATABASE()")
