from pytest_mock_resources import mysql_fixture
from sqlalchemy import text

mysql = mysql_fixture()


def test_basic_mysql_fixture(mysql):
    with mysql.connect() as conn:
        conn.execute(text("select 1"))
