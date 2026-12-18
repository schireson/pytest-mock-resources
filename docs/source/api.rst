API
===

Fixture functions
-----------------

.. automodule:: pytest_mock_resources
    :noindex:
    :members: postgres_fixture, redshift_fixture, mysql_fixture, mssql_fixture, sqlite_fixture, mongo_fixture, redis_fixture, moto_fixture

Actions
-------

.. automodule:: pytest_mock_resources.sqlalchemy
    :noindex:
    :members: Rows, Statements, StaticStatements

.. automodule:: pytest_mock_resources
    :noindex:
    :members: S3Bucket, S3Object

Credentials
-----------

.. automodule:: pytest_mock_resources.creds
    :members: Credentials

Config
------

.. automodule:: pytest_mock_resources
    :noindex:
    :members: PostgresConfig, RedshiftConfig, MysqlConfig, MssqlConfig, MongoConfig, RedisConfig, MotoConfig

Config and container fixtures
-----------------------------

Each resource defines a ``pmr_<resource>_config`` and ``pmr_<resource>_container`` fixture, and a
``<resource>_config_fixture`` factory. See :doc:`configuration/index`.

.. automodule:: pytest_mock_resources
    :noindex:
    :members: postgres_config_fixture, postgres_container_fixture, redshift_config_fixture, mysql_config_fixture, mssql_config_fixture, mongo_config_fixture, redis_config_fixture, moto_config_fixture
