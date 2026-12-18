from sqlalchemy import select, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from pytest_mock_resources import postgres_fixture, Rows, Statements, StaticStatements


class Base(DeclarativeBase):
    pass


class Example(Base):
    __tablename__ = "example"

    id: Mapped[int] = mapped_column(primary_key=True)


def add_example(session):
    # A function can do anything, so it is always run in each test's own database.
    session.add(Example(id=2))


# The first three actions are "static", so they run once per test session, into a template
# database from which each test's database is created.
#
# The last two are "dynamic", so they run again, in each test's database.
postgres = postgres_fixture(
    Base,
    Rows(Example(id=1)),
    StaticStatements("CREATE TABLE static_table (id INTEGER)"),
    Statements("CREATE TABLE statement_table (id INTEGER)"),
    add_example,
    session=True,
)


def test_all_actions_ran(postgres):
    assert postgres.scalars(select(Example.id).order_by(Example.id)).all() == [1, 2]
    postgres.execute(text("SELECT * FROM static_table"))
    postgres.execute(text("SELECT * FROM statement_table"))
