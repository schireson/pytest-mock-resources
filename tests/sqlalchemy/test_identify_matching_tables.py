import pytest
from sqlalchemy import Column, Integer, MetaData, Table

from pytest_mock_resources.sqlalchemy import identify_matching_tables
from pytest_mock_resources.sqlalchemy.compat import declarative_base

base = declarative_base()


class Thing(base):
    __tablename__ = "thing"
    id = Column(Integer, primary_key=True)


def test_identify_matching_tables_accepts_model_class():
    assert identify_matching_tables(base.metadata, Thing) == [Thing.__table__]


def test_identify_matching_tables_rejects_unknown_name():
    metadata = MetaData()
    Table("a", metadata, Column("id", Integer))

    with pytest.raises(ValueError):
        identify_matching_tables(metadata, "nope")
