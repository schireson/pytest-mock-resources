from sqlalchemy import Column, Integer

from pytest_mock_resources import postgres_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base

Base = declarative_base()


class Thing(Base):
    __tablename__ = "thing"

    id = Column(Integer, autoincrement=True, primary_key=True)


pg = postgres_fixture(Base)


def test_nested_transaction(pg):
    """Assert success with a fixture relying on being in a transaction (like SAVEPOINT)."""
    with pg.begin() as conn:
        with conn.begin_nested():
            conn.execute(Thing.__table__.insert().values({"id": 1}))
