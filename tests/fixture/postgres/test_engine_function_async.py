import pytest
from sqlalchemy import Column, Integer, String, text

from pytest_mock_resources import postgres_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base
from tests import skip_if_not_sqlalchemy2

Base = declarative_base()


class User(Base):
    __tablename__ = "user"
    __table_args__ = {"schema": "stuffs"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)


def insert_user(conn):
    conn.execute(text("insert into stuffs.user (name) values ('fake')"))


pg = postgres_fixture(Base, insert_user, async_=True)


@pytest.mark.asyncio
@skip_if_not_sqlalchemy2
async def test_async_engine_function(pg):
    async with pg.begin() as conn:
        query = await conn.execute(text("SELECT name FROM stuffs.user"))
        result = query.scalar()
    assert "fake" == result
