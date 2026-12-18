import pytest

from pytest_mock_resources import mssql_fixture, Rows
from pytest_mock_resources.sqlalchemy.compat import declarative_base
from sqlalchemy import Column, Integer, SmallInteger
from sqlalchemy.exc import DBAPIError

Base = declarative_base()


class Quarter(Base):
    __tablename__ = "quarter"

    id = Column(Integer, primary_key=True)
    year = Column(SmallInteger, nullable=False)
    quarter = Column(SmallInteger, nullable=False)


class Report(Base):
    __tablename__ = "report"

    id = Column(Integer, primary_key=True)


class Skipped(Base):
    __tablename__ = "skipped"

    id = Column(Integer, primary_key=True)


rows = Rows(Quarter(id=1, year=1, quarter=1))
mssql = mssql_fixture(Base, rows, session=True, tables=["report", "quarter"])


def test_session_mssql(mssql):
    result = mssql.query(Quarter).one()
    assert result.id == 1


def test_tables_not_listed_are_not_created(mssql):
    with pytest.raises(DBAPIError):
        mssql.query(Skipped).all()
