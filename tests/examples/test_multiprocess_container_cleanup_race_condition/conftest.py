import pytest

from pytest_mock_resources import postgres_fixture, PostgresConfig


@pytest.fixture(scope="session")
def pmr_postgres_config():
    return PostgresConfig(port=5433)


pg = postgres_fixture()
