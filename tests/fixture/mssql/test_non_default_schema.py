from sqlalchemy import Column, Integer, text

from pytest_mock_resources import mssql_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base

SchemaBase = declarative_base()


class Thing(SchemaBase):
    __tablename__ = "thing"
    __table_args__ = {"schema": "stuff"}

    id = Column(Integer, primary_key=True)


mssql = mssql_fixture(SchemaBase)


def test_mssql_fixture_creates_tables_in_a_non_default_schema(mssql):
    with mssql.connect() as conn:
        tables = conn.execute(
            text("SELECT TABLE_SCHEMA, TABLE_NAME FROM INFORMATION_SCHEMA.TABLES")
        ).fetchall()

    assert [("stuff", "thing")] == [tuple(table) for table in tables]
