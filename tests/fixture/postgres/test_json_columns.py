from sqlalchemy import Column, Integer
from sqlalchemy.dialects.postgresql import JSON, JSONB

from pytest_mock_resources import postgres_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base, select

Base = declarative_base()


class ColumnTypesTable(Base):
    __tablename__ = "column_types_table"

    id = Column(Integer, autoincrement=True, primary_key=True)
    json = Column(JSON(none_as_null=True))
    jsonb = Column(JSONB(none_as_null=True))


column_types_table = ColumnTypesTable.__table__

pg = postgres_fixture(Base)


def test_json_column_pg(pg):
    with pg.begin() as conn:
        conn.execute(column_types_table.insert().values(id=1, json={"foo": 2}))
        result = conn.execute(select(column_types_table.c.json)).scalar()
        assert result == {"foo": 2}


def test_jsonb_column_pg(pg):
    with pg.begin() as conn:
        conn.execute(column_types_table.insert().values(id=1, jsonb={"foo": "bar"}))
        result = conn.execute(select(column_types_table.c.jsonb)).scalar()
        assert result == {"foo": "bar"}
