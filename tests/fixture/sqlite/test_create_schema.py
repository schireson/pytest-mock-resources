from sqlalchemy import Column, Integer, text, Unicode

from pytest_mock_resources import Rows, sqlite_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base

Base = declarative_base()


class Thing(Base):
    __tablename__ = "thing"
    __table_args__ = {"schema": "other"}

    id = Column(Integer, autoincrement=True, primary_key=True)
    name = Column(Unicode(5), nullable=False)


sqlite = sqlite_fixture(Base, Rows(Thing(id=1, name="foo")))


def test_create_schema(sqlite):
    with sqlite.begin() as conn:
        result = list(conn.execute(text("select * from other.thing")))
    assert result == [(1, "foo")]


def test_create_all(sqlite):
    Base.metadata.create_all(bind=sqlite)

    with sqlite.begin() as conn:
        result = list(conn.execute(text("select * from other.thing")))
    assert result == [(1, "foo")]
