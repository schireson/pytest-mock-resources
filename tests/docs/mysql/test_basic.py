from sqlalchemy import text

from pytest_mock_resources import mysql_fixture


def count_rows(engine, table):
    with engine.connect() as conn:
        return conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()


mysql = mysql_fixture()


def test_count_rows(mysql):
    with mysql.begin() as conn:
        conn.execute(text("CREATE TABLE widget (id INTEGER PRIMARY KEY)"))
        conn.execute(text("INSERT INTO widget VALUES (1), (2)"))

    assert count_rows(mysql, "widget") == 2
