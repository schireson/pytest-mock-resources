from sqlalchemy import Column, Integer, text

from pytest_mock_resources import mssql_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base

TwoTableBase = declarative_base()


class Kept(TwoTableBase):
    __tablename__ = "kept"

    id = Column(Integer, primary_key=True)


class Skipped(TwoTableBase):
    __tablename__ = "skipped"

    id = Column(Integer, primary_key=True)


mssql = mssql_fixture(TwoTableBase, tables=["kept"])


def test_mssql_fixture_with_tables_creates_only_those_tables(mssql):
    with mssql.connect() as conn:
        rows = conn.execute(text("SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES")).fetchall()

    assert ["kept"] == [row[0] for row in rows]
