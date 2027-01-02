import pytest
import sqlalchemy
from sqlalchemy import Column, Integer, SmallInteger, text

from pytest_mock_resources import postgres_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base

Base = declarative_base()


class Quarter(Base):
    __tablename__ = "quarter"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True)
    year = Column(SmallInteger, nullable=False)
    quarter = Column(SmallInteger, nullable=False)


class Report(Base):
    __tablename__ = "report"

    id = Column(Integer, primary_key=True)


pg_implicit_schema = postgres_fixture(Base, tables=["report"])
pg_explicit_schema = postgres_fixture(Base, tables=["public.quarter"])


def test_implicit_schema(pg_implicit_schema):
    with pg_implicit_schema.begin() as conn:
        conn.execute(text("select * from report"))
        with pytest.raises(sqlalchemy.exc.ProgrammingError):
            conn.execute(text("select * from public.quarter"))


def test_explicit_schema(pg_explicit_schema):
    with pg_explicit_schema.begin() as conn:
        conn.execute(text("select * from quarter"))
        with pytest.raises(sqlalchemy.exc.ProgrammingError):
            conn.execute(text("select * from report"))
