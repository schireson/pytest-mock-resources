from sqlalchemy import select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from pytest_mock_resources import postgres_fixture


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "user_account"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]


def create_user(session, name):
    session.add(User(name=name))
    session.commit()


def get_user_names(session):
    return list(session.scalars(select(User.name).order_by(User.name)))


# Creates a fixture named `pg`, whose database has all of `Base`'s tables.
pg = postgres_fixture(Base, session=True)


def test_create_user(pg):
    create_user(pg, "Harold")
    create_user(pg, "Catherine")

    assert get_user_names(pg) == ["Catherine", "Harold"]


def test_every_test_starts_with_an_empty_database(pg):
    assert get_user_names(pg) == []
