import pytest
from sqlalchemy import Column, Integer, Numeric, text
from sqlalchemy.exc import SAWarning

from pytest_mock_resources import sqlite_fixture
from pytest_mock_resources.sqlalchemy.compat import declarative_base, select
from tests import is_at_least_sqlalchemy2

NumericBase = declarative_base()


class NumericTable(NumericBase):
    __tablename__ = "numeric"

    id = Column(Integer, autoincrement=True, primary_key=True)
    value = Column(Numeric(), nullable=False)


sqlite_with_warnings = sqlite_fixture(NumericBase, decimal_warnings=True)
sqlite_without_warnings = sqlite_fixture(NumericBase)


@pytest.mark.skipif(is_at_least_sqlalchemy2, reason="SQLAlchemy 2 does not emit the warning")
def test_decimal_warnings_enabled(sqlite_with_warnings):
    with sqlite_with_warnings.begin() as conn:
        conn.execute(text("INSERT INTO numeric (id, value) VALUES (1, 1)"))
        with pytest.warns(SAWarning):
            conn.execute(select(NumericTable.__table__.c.value)).scalar()


@pytest.mark.filterwarnings("error")
def test_decimal_warnings_disabled(sqlite_without_warnings):
    with sqlite_without_warnings.begin() as conn:
        conn.execute(text("INSERT INTO numeric (id, value) VALUES (1, 1)"))
        conn.execute(select(NumericTable.__table__.c.value)).scalar()
