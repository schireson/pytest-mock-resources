import pytest
from sqlalchemy import create_engine, text


@pytest.fixture
def warehouse(pmr_postgres_container):
    # The container fixture yields the fully resolved config of the (running) container, which
    # is everything required to connect to it yourself.
    url = pmr_postgres_container.credentials(pmr_postgres_container.root_database).as_url()
    engine = create_engine(url)
    yield engine
    engine.dispose()


def test_connect_to_the_container(warehouse):
    with warehouse.connect() as conn:
        assert conn.execute(text("SELECT 1")).scalar() == 1
