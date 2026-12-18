from sqlalchemy import Column, Integer, SmallInteger, text

from pytest_mock_resources import mysql_fixture, Rows
from pytest_mock_resources.sqlalchemy.compat import declarative_base

Base = declarative_base()


class Quarter(Base):
    __tablename__ = "quarter"

    id = Column(Integer, primary_key=True)
    year = Column(SmallInteger, nullable=False)
    quarter = Column(SmallInteger, nullable=False)


SecondBase = declarative_base()


class Report(SecondBase):
    __tablename__ = "report"

    id = Column(Integer, primary_key=True)


rows = Rows(Quarter(id=1, year=2012, quarter=1), Quarter(id=2, year=2012, quarter=2), Report(id=3))
mysql = mysql_fixture(rows, session=True)


def test_2_bases_mysql(mysql):
    execute = mysql.execute(text("SELECT * FROM quarter ORDER BY id"))
    assert [(1, 2012, 1), (2, 2012, 2)] == list(execute)

    execute = mysql.execute(text("SELECT * FROM report"))
    assert [(3,)] == list(execute)
