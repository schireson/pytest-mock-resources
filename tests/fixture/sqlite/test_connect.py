from pytest_mock_resources import sqlite_fixture
from sqlalchemy import text

sqlite = sqlite_fixture()


def test_basic_sqlite_fixture(sqlite):
    with sqlite.connect() as conn:
        conn.execute(text("select 1"))
