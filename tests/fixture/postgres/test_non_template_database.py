import pytest
from sqlalchemy import Column, Integer, String, text

from pytest_mock_resources import postgres_fixture, Rows
from pytest_mock_resources.sqlalchemy.compat import declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "user"
    __table_args__ = {"schema": "stuffs"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)


additional_rows = Rows(User(name="Perrier"), User(name="Mug"))

pg = postgres_fixture(Base, additional_rows, template_database=False)


@pytest.mark.parametrize("run", range(5))
def test_non_template_database(pg, run):
    with pg.begin() as conn:
        execute = conn.execute(text("SELECT name FROM stuffs.user")).fetchall()
        result = sorted([row[0] for row in execute])
        assert ["Mug", "Perrier"] == result
