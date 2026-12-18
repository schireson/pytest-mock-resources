import pytest

import sqlalchemy
from pytest_mock_resources import sqlite_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base
from sqlalchemy import Column, Integer, text, Unicode

Base = declarative_base()


class Thing(Base):
    __tablename__ = "thing"

    id = Column(Integer, autoincrement=True, primary_key=True)
    name = Column(Unicode(5), nullable=False)


class Other(Base):
    __tablename__ = "other"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, autoincrement=True, primary_key=True)
    name = Column(Unicode(5), nullable=False)


class Other2(Base):
    __tablename__ = "other"
    __table_args__ = {"schema": "other"}

    id = Column(Integer, autoincrement=True, primary_key=True)


sqlite_model = sqlite_fixture(Base, tables=[Thing], session=True)
sqlite_table = sqlite_fixture(Base, tables=[Thing.__table__], session=True)
sqlite_name_implicit_schema = sqlite_fixture(Base, tables=["thing"], session=True)
sqlite_name_explicit_schema = sqlite_fixture(Base, tables=["other.other"], session=True)
sqlite_name_bad_table = sqlite_fixture(Base, tables=["foo"], session=True)
sqlite_duplicate = sqlite_fixture(
    Base, tables=[Thing, Other2.__table__, "thing", "other.other"], session=True
)
sqlite_glob = sqlite_fixture(Base, tables=["*.other"], session=True)


class TestTablesArg:
    def test_model_object(self, sqlite_model):
        sqlite_model.execute(text("select * from thing"))
        with pytest.raises(sqlalchemy.exc.OperationalError):
            sqlite_model.execute(text("select * from other.other"))

    def test_table_object(self, sqlite_table):
        sqlite_table.execute(text("select * from thing"))
        with pytest.raises(sqlalchemy.exc.OperationalError):
            sqlite_table.execute(text("select * from other.other"))

    def test_table_name_implicit_schema(self, sqlite_name_implicit_schema):
        sqlite_name_implicit_schema.execute(text("select * from thing"))
        with pytest.raises(sqlalchemy.exc.OperationalError):
            sqlite_name_implicit_schema.execute(text("select * from other.other"))

    def test_table_name_explicit_schema(self, sqlite_name_explicit_schema):
        sqlite_name_explicit_schema.execute(text("select * from other.other"))
        with pytest.raises(sqlalchemy.exc.OperationalError):
            sqlite_name_explicit_schema.execute(text("select * from public.other"))

    @pytest.mark.xfail(strict=True, raises=ValueError)
    def test_table_name_bad_name(self, sqlite_name_bad_table):
        pass

    def test_table_duplicate(self, sqlite_duplicate):
        sqlite_duplicate.execute(text("select * from thing"))
        sqlite_duplicate.execute(text("select * from other.other"))
        with pytest.raises(sqlalchemy.exc.OperationalError):
            sqlite_duplicate.execute(text("select * from public.other"))

    def test_glob(self, sqlite_glob):
        with pytest.raises(sqlalchemy.exc.OperationalError):
            sqlite_glob.execute(text("select * from thing"))

        sqlite_glob.execute(text("select * from other.other"))
        sqlite_glob.execute(text("select * from public.other"))
