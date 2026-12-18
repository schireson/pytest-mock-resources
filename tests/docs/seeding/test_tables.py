from sqlalchemy import inspect
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from pytest_mock_resources import sqlite_fixture


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "user_account"

    id: Mapped[int] = mapped_column(primary_key=True)


class Order(Base):
    __tablename__ = "order_item"

    id: Mapped[int] = mapped_column(primary_key=True)


class AuditLog(Base):
    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(primary_key=True)


# Accepts models, table objects, exact names, and glob patterns.
db = sqlite_fixture(Base, tables=[User, "order_*"])


def test_only_the_listed_tables_exist(db):
    assert sorted(inspect(db).get_table_names()) == ["order_item", "user_account"]
