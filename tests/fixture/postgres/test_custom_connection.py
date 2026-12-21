from sqlalchemy import create_engine, text

from pytest_mock_resources import postgres_fixture
from pytest_mock_resources.sqlalchemy import compat as sa_compat

pg = postgres_fixture()


def test_create_custom_connection(pg):
    creds = pg.pmr_credentials
    engine = create_engine(
        "{drivername}://{username}:{password}@{host}:{port}/{database}?sslmode=disable".format(
            drivername=creds.drivername,
            database=creds.database,
            username=creds.username,
            password=creds.password,
            host=creds.host,
            port=creds.port,
        ),
        isolation_level="AUTOCOMMIT",
    )

    with engine.connect() as conn:
        conn.execute(text("select 1"))
    engine.dispose()


def test_create_custom_connection_from_dict(pg):
    engine = create_engine(
        "{drivername}://{username}:{password}@{host}:{port}/{database}?sslmode=disable".format(
            **dict(pg.pmr_credentials)
        ),
        isolation_level="AUTOCOMMIT",
    )

    with engine.connect() as conn:
        conn.execute(text("select 1"))
    engine.dispose()


def test_create_custom_connection_url(pg):
    url = sa_compat.URL(**pg.pmr_credentials.as_sqlalchemy_url_kwargs())
    engine = create_engine(url, isolation_level="AUTOCOMMIT")
    with engine.connect() as conn:
        conn.execute(text("select 1"))
    engine.dispose()
