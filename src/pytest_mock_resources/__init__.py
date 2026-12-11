from importlib import import_module
from typing import TYPE_CHECKING

from pytest_mock_resources.companions import (  # noqa
    pytest_collectstart,
    pytest_plugin_registered,
)
from pytest_mock_resources.container import get_container
from pytest_mock_resources.creds import Credentials
from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.fixture import (
    create_mongo_fixture,
    create_moto_fixture,
    create_mssql_fixture,
    create_mysql_fixture,
    create_postgres_config_fixture,
    create_postgres_container_fixture,
    create_postgres_fixture,
    create_redis_fixture,
    create_redshift_fixture,
    create_sqlite_fixture,
    mongo_config_fixture,
    mongo_fixture,
    moto_config_fixture,
    moto_fixture,
    mssql_config_fixture,
    mssql_fixture,
    mysql_config_fixture,
    mysql_fixture,
    pmr_mongo_config,
    pmr_mongo_container,
    pmr_moto_config,
    pmr_moto_container,
    pmr_mssql_config,
    pmr_mssql_container,
    pmr_mysql_config,
    pmr_mysql_container,
    pmr_postgres_config,
    pmr_postgres_container,
    pmr_redis_config,
    pmr_redis_container,
    pmr_redshift_config,
    pmr_redshift_container,
    postgres_config_fixture,
    postgres_container_fixture,
    postgres_fixture,
    redis_config_fixture,
    redis_fixture,
    redshift_config_fixture,
    redshift_fixture,
    S3Bucket,
    S3Object,
    sqlite_fixture,
)
from pytest_mock_resources.fixture.mongo.config import MongoConfig
from pytest_mock_resources.fixture.moto.config import MotoConfig
from pytest_mock_resources.fixture.mssql.config import MssqlConfig
from pytest_mock_resources.fixture.mysql.config import MysqlConfig
from pytest_mock_resources.fixture.postgres.config import PostgresConfig
from pytest_mock_resources.fixture.redis.config import RedisConfig
from pytest_mock_resources.fixture.redshift.config import RedshiftConfig
from pytest_mock_resources.hooks import (  # noqa
    pytest_addoption,
    pytest_configure,
    pytest_itemcollected,
    pytest_sessionfinish,
)

if TYPE_CHECKING:
    from pytest_mock_resources.sqlalchemy import Rows, Statements, StaticStatements

__all__ = [
    "Credentials",
    "MongoConfig",
    "MotoConfig",
    "MssqlConfig",
    "MysqlConfig",
    "PostgresConfig",
    "RedisConfig",
    "RedshiftConfig",
    "Rows",
    "Statements",
    "StaticStatements",
    "S3Bucket",
    "S3Object",
    "mongo_fixture",
    "create_mongo_fixture",
    "moto_fixture",
    "create_moto_fixture",
    "mssql_fixture",
    "create_mssql_fixture",
    "mysql_fixture",
    "create_mysql_fixture",
    "postgres_fixture",
    "create_postgres_fixture",
    "postgres_config_fixture",
    "create_postgres_config_fixture",
    "postgres_container_fixture",
    "create_postgres_container_fixture",
    "redis_fixture",
    "create_redis_fixture",
    "redshift_fixture",
    "create_redshift_fixture",
    "sqlite_fixture",
    "create_sqlite_fixture",
    "get_container",
    "mongo_config_fixture",
    "pmr_mongo_config",
    "pmr_mongo_container",
    "moto_config_fixture",
    "pmr_moto_config",
    "pmr_moto_container",
    "mssql_config_fixture",
    "pmr_mssql_config",
    "pmr_mssql_container",
    "mysql_config_fixture",
    "pmr_mysql_config",
    "pmr_mysql_container",
    "pmr_postgres_config",
    "pmr_postgres_container",
    "redis_config_fixture",
    "pmr_redis_config",
    "pmr_redis_container",
    "redshift_config_fixture",
    "pmr_redshift_config",
    "pmr_redshift_container",
]

# These names require `sqlalchemy`, so they're imported on first access rather than at import time.
_SQLALCHEMY_EXPORTS = {
    "Rows": "pytest_mock_resources.sqlalchemy",
    "Statements": "pytest_mock_resources.sqlalchemy",
    "StaticStatements": "pytest_mock_resources.sqlalchemy",
}


def __getattr__(name: str):
    module_name = _SQLALCHEMY_EXPORTS.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

    with require_extra(sqlalchemy="sqlalchemy"):
        module = import_module(module_name)

    return getattr(module, name)
