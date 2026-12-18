import pytest

from pytest_mock_resources import postgres_fixture, Rows
from pytest_mock_resources.sqlalchemy.compat import declarative_base, select
from sqlalchemy import Column, Integer, SmallInteger
from tests import skip_if_not_sqlalchemy2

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


rows = Rows(Quarter(id=1, year=1, quarter=1))
pg = postgres_fixture(Base, rows, session=True, tables=["report", "public.quarter"])
pg_async = postgres_fixture(
    Base, rows, session=True, tables=["report", "public.quarter"], async_=True
)


def test_session_pg(pg):
    result = pg.query(Quarter).one()
    assert result.id == 1


@pytest.mark.asyncio
@skip_if_not_sqlalchemy2
async def test_session_pg_async(pg_async):
    result = (await pg_async.execute(select(Quarter))).scalars().one()
    assert result.id == 1
