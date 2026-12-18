from sqlalchemy import text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from pytest_mock_resources import sqlite_fixture


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "user_account"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]


# Every table defined on `Base` is created before each test.
db = sqlite_fixture(Base)
# The metadata itself can be used in place of the declarative base.
db_from_metadata = sqlite_fixture(Base.metadata)


def test_tables_exist(db):
    with db.begin() as conn:
        conn.execute(text("INSERT INTO user_account (id, name) VALUES (1, 'Beef')"))
        names = conn.execute(text("SELECT name FROM user_account")).scalars().all()

    assert names == ["Beef"]


def test_metadata_tables_exist(db_from_metadata):
    with db_from_metadata.connect() as conn:
        assert conn.execute(text("SELECT COUNT(*) FROM user_account")).scalar() == 0
