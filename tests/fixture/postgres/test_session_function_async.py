import pytest

from pytest_mock_resources import postgres_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base
from sqlalchemy import Column, ForeignKey, Integer, String, text
from sqlalchemy.orm import relationship
from tests import skip_if_not_sqlalchemy2

Base = declarative_base()


class User(Base):
    __tablename__ = "user"
    __table_args__ = {"schema": "stuffs"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)

    objects = relationship("Object", back_populates="owner", uselist=True)  # type: ignore


class Object(Base):
    __tablename__ = "object"
    __table_args__ = {"schema": "stuffs"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    belongs_to = Column(Integer, ForeignKey("stuffs.user.id"))

    owner = relationship("User", back_populates="objects", uselist=False)  # type: ignore


def async_session_function(session):
    session.add(User(name="Fake Name", objects=[Object(name="Boots")]))


pg = postgres_fixture(Base, async_session_function, async_=True, session=True)


@pytest.mark.asyncio
@pytest.mark.parametrize("run", range(5))
@skip_if_not_sqlalchemy2
async def test_session_function_async(pg, run):
    """Run the test more than once (i.e. 5 times) to ensure fixture is stateless."""
    execute = await pg.execute(text("SELECT * FROM stuffs.object"))
    owner_id = sorted([row[2] for row in execute])[0]
    execute = await pg.execute(text(f"SELECT * FROM stuffs.user where id = {owner_id}"))
    result = [row[1] for row in execute]
    assert result == ["Fake Name"]
