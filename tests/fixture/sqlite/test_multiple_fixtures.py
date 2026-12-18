from pytest_mock_resources import sqlite_fixture
from sqlalchemy import text

sqlite = sqlite_fixture()
sqlite_2 = sqlite_fixture()


def test_multiple_sqlite_fixtures(sqlite_2, sqlite):
    with sqlite.begin() as conn:
        conn.execute(text("create table thing (id integer)"))
    with sqlite_2.begin() as conn:
        conn.execute(text("create table thing (id integer)"))
