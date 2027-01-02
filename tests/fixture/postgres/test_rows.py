from sqlalchemy import Column, Integer, SmallInteger, text

from pytest_mock_resources import postgres_fixture, Rows
from pytest_mock_resources.sqlalchemy.compat import declarative_base

Base = declarative_base()


class Quarter(Base):
    __tablename__ = "quarter"

    id = Column(Integer, primary_key=True)
    year = Column(SmallInteger, nullable=False)
    quarter = Column(SmallInteger, nullable=False)


rows = Rows(
    Quarter(id=1, year=2012, quarter=1),
    Quarter(id=2, year=2012, quarter=2),
    Quarter(id=3, year=2012, quarter=3),
    Quarter(id=4, year=2012, quarter=4),
)

pg = postgres_fixture(rows)


def test_rows_postgres(pg):
    with pg.begin() as conn:
        execute = conn.execute(
            text(
                """
            SELECT *
            FROM quarter
            ORDER BY id
            """
            )
        )
    assert [(1, 2012, 1), (2, 2012, 2), (3, 2012, 3), (4, 2012, 4)] == list(execute)
