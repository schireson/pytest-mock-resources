import pytest

from pytest_mock_resources import (
    MongoConfig,
    MotoConfig,
    MssqlConfig,
    MysqlConfig,
    PostgresConfig,
    RedisConfig,
    RedshiftConfig,
)


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    for name in ("CI", "PYTEST_MOCK_RESOURCES_HOST"):
        monkeypatch.delenv(name, raising=False)


# The default images are part of the (current) behavior, and change only intentionally.
@pytest.mark.parametrize(
    "config_cls,image,version_image",
    [
        (PostgresConfig, "postgres:9.6.10-alpine", "postgres:18"),
        (RedshiftConfig, "postgres:9.6.10-alpine", "postgres:18"),
        (MysqlConfig, "mysql:5.6", "mysql:18"),
        (
            MssqlConfig,
            "mcr.microsoft.com/mssql/server:2025-latest",
            "mcr.microsoft.com/mssql/server:18",
        ),
        (MongoConfig, "mongo:3.6", "mongo:18"),
        (RedisConfig, "redis:5.0.7", "redis:18"),
        (MotoConfig, "motoserver/moto:4.0.6", "motoserver/moto:18"),
    ],
)
def test_images(config_cls, image, version_image):
    assert config_cls().resolve().image == image
    assert config_cls(version="18").resolve().image == version_image
    assert config_cls(image="explicit:1", version="18").resolve().image == "explicit:1"


def test_redshift_inherits_postgres_defaults():
    redshift = RedshiftConfig().resolve()
    postgres = PostgresConfig().resolve()

    assert redshift.port == postgres.port
    assert redshift.username == postgres.username
    assert redshift.root_database == postgres.root_database
    assert redshift.name != postgres.name


@pytest.mark.parametrize(
    "config_cls,container_port",
    [
        (PostgresConfig, 5432),
        (RedshiftConfig, 5432),
        (MysqlConfig, 3306),
        (MssqlConfig, 1433),
        (MongoConfig, 27017),
        (RedisConfig, 6379),
        (MotoConfig, 5000),
    ],
)
def test_ports(config_cls, container_port):
    assert config_cls(port=1234).resolve().ports() == {container_port: 1234}
