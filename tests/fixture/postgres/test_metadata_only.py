from sqlalchemy import Column, Integer, String, text

from pytest_mock_resources import postgres_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "user"
    __table_args__ = {"schema": "stuffs"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)


pg = postgres_fixture(Base.metadata, session=True)


def test_metadata_only(pg):
    execute = pg.execute(text("SELECT * FROM stuffs.user"))

    result = sorted([row[0] for row in execute])
    assert [] == result
