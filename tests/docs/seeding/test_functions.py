from sqlalchemy import ForeignKey, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from pytest_mock_resources import sqlite_fixture


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "user_account"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    objects: Mapped[list["Object"]] = relationship(back_populates="owner")


class Object(Base):
    __tablename__ = "object"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    owner_id: Mapped[int] = mapped_column(ForeignKey("user_account.id"))
    owner: Mapped[User] = relationship(back_populates="objects")


def seed(session):
    # Receives the same kind of object the test does: a session here, because of `session=True`.
    session.add(User(name="Fake Name", objects=[Object(name="Boots")]))


db = sqlite_fixture(Base, seed, session=True)


def test_seeded_by_function(db):
    assert db.scalars(select(Object.name)).all() == ["Boots"]
    assert db.scalar(select(User.name)) == "Fake Name"
