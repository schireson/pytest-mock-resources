import pytest
from sqlalchemy import Column, Integer, String, text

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

pg = postgres_fixture(rows, temp_table, additional_rows, session=True)


@pytest.mark.parametrize("run", range(5))
def test_ordered_actions(pg, run):
    """Assert a temp table created in a Statements is accessible to a session based fixture.

    Run the test 5 times to ensure fixture is stateless
    """
    execute = pg.execute(text("SELECT * FROM user1"))
    result = sorted([row[0] for row in execute])
    assert ["Gump1", "Harold1"] == result
