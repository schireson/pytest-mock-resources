from sqlalchemy import text

from pytest_mock_resources import mysql_fixture

mysql = mysql_fixture()
mysql_2 = mysql_fixture()


def test_multiple_mysql_fixture(mysql_2, mysql):
    with mysql.connect() as conn:
        conn.execute(text("select 1"))
    with mysql_2.connect() as conn:
        conn.execute(text("select 1"))
