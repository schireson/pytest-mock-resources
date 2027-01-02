from sqlalchemy import Column, Integer, SmallInteger, text
from sqlalchemy.orm import sessionmaker

from pytest_mock_resources import Rows, sqlite_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base
from tests import skip_if_sqlalchemy2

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
sqlite2 = sqlite_fixture(PGBase, rows, session=sessionmaker(autocommit=True))


class TestSessionArg:
    def test_session(self, sqlite):
        result = sqlite.query(Quarter).one()
        assert result.id == 1

        sqlite.execute(text("INSERT INTO report (id) VALUES (1)"))

        sqlite.rollback()
        result = sqlite.query(Report).all()
        assert len(result) == 0

    @skip_if_sqlalchemy2
    def test_session2(self, sqlite2):
        sqlite2.execute(text("INSERT INTO report (id) VALUES (1)"))
        sqlite2.rollback()
        result = sqlite2.query(Report).all()
        assert len(result) == 1
