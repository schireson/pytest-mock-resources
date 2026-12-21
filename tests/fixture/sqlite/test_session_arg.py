from sqlalchemy import Column, Integer, SmallInteger, text

from pytest_mock_resources import Rows, sqlite_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base

PGBase = declarative_base()


class Quarter(PGBase):
    __tablename__ = "quarter"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True)
    year = Column(SmallInteger, nullable=False)
    quarter = Column(SmallInteger, nullable=False)


class Report(PGBase):
    __tablename__ = "report"

    id = Column(Integer, primary_key=True)


rows = Rows(Quarter(id=1, year=1, quarter=1))
sqlite = sqlite_fixture(PGBase, rows, session=True)


class TestSessionArg:
    def test_session(self, sqlite):
        result = sqlite.query(Quarter).one()
        assert result.id == 1

        sqlite.execute(text("INSERT INTO report (id) VALUES (1)"))

        sqlite.rollback()
        result = sqlite.query(Report).all()
        assert len(result) == 0
