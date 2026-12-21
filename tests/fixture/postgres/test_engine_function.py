from sqlalchemy import Column, Integer, String, text

from pytest_mock_resources import postgres_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "user"
    __table_args__ = {"schema": "stuffs"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)


pg = postgres_fixture(
    Base,
    lambda engine: engine.execute(text("insert into stuffs.user (name) values ('fake')")),
)


def test_engine_function(pg):
    with pg.connect() as conn:
        result = conn.execute(text("SELECT name FROM stuffs.user")).scalar()
        assert "fake" == result
