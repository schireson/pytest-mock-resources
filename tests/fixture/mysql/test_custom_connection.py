from sqlalchemy import create_engine, text

from pytest_mock_resources import mysql_fixture
from pytest_mock_resources.sqlalchemy import compat as sa_compat

mysql = mysql_fixture()


def test_create_custom_connection_url(mysql, mysql_credentials):
    engine = create_engine(mysql_credentials.as_url())
    with engine.connect() as conn:
        conn.execute(text("select 1"))
    engine.dispose()


def test_create_custom_connection_from_url_kwargs(mysql, mysql_credentials):
    url = sa_compat.URL(**mysql_credentials.as_sqlalchemy_url_kwargs())
    engine = create_engine(url)
    with engine.connect() as conn:
        conn.execute(text("select 1"))
    engine.dispose()
