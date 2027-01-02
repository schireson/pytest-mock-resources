import pytest
from sqlalchemy import Column, Integer, String, text
from sqlalchemy.exc import ProgrammingError

from pytest_mock_resources import postgres_fixture, Rows, Statements
from pytest_mock_resources.sqlalchemy.compat import declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "user"
    __table_args__ = {"schema": "stuffs"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)


rows = Rows(User(name="Harold"), User(name="Gump"))
additional_rows = Rows(User(name="Perrier"), User(name="Mug"))
temp_table = Statements(
    "CREATE TEMP TABLE user1 as SELECT DISTINCT CONCAT(name, 1) as name FROM stuffs.user"
)

pg_session = postgres_fixture(
    rows, temp_table, additional_rows, session=True, actions_share_transaction=False
)
pg = postgres_fixture(rows, temp_table, additional_rows, actions_share_transaction=False)


def test_session_is_not_shared(pg_session):
    """Assert the temp table is not accessible when not using the shared transaction option."""
    with pytest.raises(ProgrammingError):
        pg_session.execute(text("SELECT * FROM user1"))


def test_engine_is_not_shared(pg):
    """Assert the temp table is not accessible when not using the shared transaction option."""
    with pytest.raises(ProgrammingError):
        with pg.begin() as conn:
            conn.execute(text("SELECT * FROM user1"))
