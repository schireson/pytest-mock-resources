from datetime import datetime, timedelta, tzinfo

from sqlalchemy import Column, DateTime, Integer

from pytest_mock_resources import sqlite_fixture
from pytest_mock_resources.fixture.sqlite.fixture import utc
from pytest_mock_resources.sqlalchemy.compat import declarative_base, select

DateTimeBase = declarative_base()


class DTTable(DateTimeBase):
    __tablename__ = "dt"

    id = Column(Integer, autoincrement=True, primary_key=True)
    dt = Column(DateTime())
    dt_tz = Column(DateTime(timezone=True))


dt_table = DTTable.__table__
sqlite = sqlite_fixture(DateTimeBase)


class Foo(tzinfo):
    __slots__ = ()

    def utcoffset(self, _):
        return timedelta(hours=-4)

    def dst(self, _):
        return timedelta(hours=-4)

    def tzname(self, _):
        return "foo"


def test_dt_column_naive_input(sqlite):
    with sqlite.begin() as conn:
        conn.execute(DTTable.__table__.insert().values(id=1, dt=datetime(2018, 1, 1, 5, 0, 0)))
        result = conn.execute(select(dt_table.c.dt)).scalar()
    assert result == datetime(2018, 1, 1, 5, 0, 0)


def test_dt_column_tzaware_input(sqlite):
    with sqlite.begin() as conn:
        conn.execute(
            DTTable.__table__.insert().values(id=1, dt=datetime(2018, 1, 1, 5, 0, 0, tzinfo=Foo()))
        )
        result = conn.execute(select(dt_table.c.dt)).scalar()
    assert result == datetime(2018, 1, 1, 9, 0, 0)


def test_dt_tz_column_naive_input(sqlite):
    with sqlite.begin() as conn:
        conn.execute(DTTable.__table__.insert().values(id=1, dt_tz=datetime(2018, 1, 1, 5, 0, 0)))
        result = conn.execute(select(dt_table.c.dt_tz)).scalar()
    assert result == datetime(2018, 1, 1, 5, 0, 0, tzinfo=utc)


def test_dt_tz_column_tzaware_input(sqlite):
    with sqlite.begin() as conn:
        conn.execute(
            DTTable.__table__.insert().values(
                id=1, dt_tz=datetime(2018, 1, 1, 5, 0, 0, tzinfo=Foo())
            )
        )
        result = conn.execute(select(dt_table.c.dt_tz)).scalar()
    assert result == datetime(2018, 1, 1, 9, 0, 0, tzinfo=utc)
