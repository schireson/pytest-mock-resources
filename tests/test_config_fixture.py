import pytest

from pytest_mock_resources import (
    create_postgres_config_fixture,
    mongo_config_fixture,
    MongoConfig,
    moto_config_fixture,
    MotoConfig,
    mssql_config_fixture,
    MssqlConfig,
    mysql_config_fixture,
    MysqlConfig,
    postgres_config_fixture,
    PostgresConfig,
    redis_config_fixture,
    RedisConfig,
    redshift_config_fixture,
    RedshiftConfig,
)

pmr_postgres_config = postgres_config_fixture(scope="module", version="16")


def test_static_config_fixture(pmr_postgres_config):
    assert isinstance(pmr_postgres_config, PostgresConfig)
    assert pmr_postgres_config.image == "postgres:16"


@pytest.mark.parametrize(
    "factory,config_cls",
    [
        (mongo_config_fixture, MongoConfig),
        (moto_config_fixture, MotoConfig),
        (mssql_config_fixture, MssqlConfig),
        (mysql_config_fixture, MysqlConfig),
        (postgres_config_fixture, PostgresConfig),
        (redis_config_fixture, RedisConfig),
        (redshift_config_fixture, RedshiftConfig),
    ],
)
def test_factories_accept_scope_and_kwargs(factory, config_cls):
    fixture = factory(scope="function", image="foo:bar")
    config = fixture.__wrapped__()
    assert isinstance(config, config_cls)
    assert config.image == "foo:bar"


def test_config_is_resolved_when_requested_not_when_defined(monkeypatch):
    fixture = postgres_config_fixture()
    monkeypatch.setenv("PMR_POSTGRES_VERSION", "15")

    assert fixture.__wrapped__().image == "postgres:15"


def test_config_fixture_accepts_a_base_config():
    fixture = postgres_config_fixture(PostgresConfig(root_database="foo"), version="15")

    config = fixture.__wrapped__()
    assert config.root_database == "foo"
    assert config.image == "postgres:15"


def test_config_fixture_accepts_only_a_base_config():
    fixture = postgres_config_fixture(PostgresConfig(root_database="foo"))
    assert fixture.__wrapped__().root_database == "foo"


def test_create_postgres_config_fixture_is_retained():
    assert create_postgres_config_fixture is postgres_config_fixture
