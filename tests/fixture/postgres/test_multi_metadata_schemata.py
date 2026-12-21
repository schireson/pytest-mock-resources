from sqlalchemy import Column, Integer, text

from pytest_mock_resources import postgres_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base

Base = declarative_base()


class Foo(Base):
    __tablename__ = "foo"
    __table_args__ = {"schema": "foo"}

    id = Column(Integer, primary_key=True, autoincrement=True)


Base2 = declarative_base()


class Bar(Base2):
    __tablename__ = "bar"
    __table_args__ = {"schema": "bar"}

    id = Column(Integer, primary_key=True, autoincrement=True)


pg = postgres_fixture(Base, Base2)


def test_creates_all_metadata_schemas(pg):
    """Assert that schemas are automatically created, given more than one input MetaData.

    Addresses bug which set test-state in such a way that only the first MetaData's
    schemas were created.
    """
    with pg.connect() as conn:
        result = conn.execute(text("select * from foo.foo")).fetchall()
        assert len(result) == 0

        result = conn.execute(text("select * from bar.bar")).fetchall()
        assert len(result) == 0
        # We dont need much in the way of assertions. You would see
        # database errors from the nonexistence of these schemas/tables.
