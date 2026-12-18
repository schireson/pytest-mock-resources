import pytest

from pytest_mock_resources import sqlite_fixture
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.schema import CreateSchema, DropSchema

sqlite = sqlite_fixture()


def test_a_created_schema_can_be_dropped(sqlite):
    with sqlite.begin() as conn:
        conn.execute(CreateSchema("other"))
        conn.execute(text("create table other.thing (id integer)"))

    # DETACH cannot run inside the transaction which used the schema.
    with sqlite.connect() as conn:
        conn.execute(DropSchema("other"))

    with sqlite.begin() as conn:
        with pytest.raises(OperationalError):
            conn.execute(text("select * from other.thing"))
