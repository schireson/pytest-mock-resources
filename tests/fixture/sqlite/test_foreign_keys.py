import pytest
from sqlalchemy import Column, ForeignKey, Integer, text, Unicode
from sqlalchemy.exc import IntegrityError

from pytest_mock_resources import Rows, sqlite_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base

Base = declarative_base()


class Thing(Base):
    __tablename__ = "thing"
    __table_args__ = {"schema": "other"}

    id = Column(Integer, autoincrement=True, primary_key=True)
    name = Column(Unicode(5), nullable=False)


class Fk(Base):
    __tablename__ = "fk"
    __table_args__ = {"schema": "other"}

    id = Column(Integer, autoincrement=True, primary_key=True)
    thing_id = Column(Integer, ForeignKey("other.thing.id"), nullable=False)


sqlite = sqlite_fixture(Base, Rows(Thing(id=1, name="foo")))


def test_foreign_keys(sqlite):
    with sqlite.begin() as conn:
        conn.execute(text("INSERT INTO other.fk (id, thing_id) VALUES (1, 1)"))
        with pytest.raises(IntegrityError):
            conn.execute(text("INSERT INTO other.fk (id, thing_id) VALUES (2, 2)"))
