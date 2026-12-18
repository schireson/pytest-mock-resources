from sqlalchemy import select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from pytest_mock_resources import postgres_fixture


class Base(DeclarativeBase):
    pass


class Widget(Base):
    __tablename__ = "widget"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]


# `session=True` yields a `sqlalchemy.orm.Session` rather than an `Engine`.
postgres = postgres_fixture(Base, session=True)


def test_widget(postgres):
    postgres.add(Widget(name="sprocket"))
    postgres.commit()

    assert postgres.scalars(select(Widget.name)).all() == ["sprocket"]
