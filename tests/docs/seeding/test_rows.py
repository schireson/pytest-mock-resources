from sqlalchemy import select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from pytest_mock_resources import Rows, sqlite_fixture


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "user_account"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]


rows = Rows(
    User(name="Harold"),
    User(name="Catherine"),
)

# `Rows` knows which metadata its models belong to, so `Base` need not be listed first.
db = sqlite_fixture(rows, session=True)


def test_rows_are_inserted(db):
    names = db.scalars(select(User.name).order_by(User.name)).all()

    assert names == ["Catherine", "Harold"]
