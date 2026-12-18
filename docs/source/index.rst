Pytest Mock Resources
=====================

Test code which talks to real databases and services, without mocking them and without
maintaining them. ``pytest-mock-resources`` manages the lifecycle of Docker containers (or, for
SQLite, in-memory databases) and hands each test its own isolated database, client, or fake AWS
account, through pytest fixtures.

.. literalinclude:: /../../tests/docs/quickstart/test_quickstart.py
   :language: python

A query is only truly tested when it is **executed**, and that is what these fixtures make cheap.
Each test gets a brand new database, which has already been populated with your tables and data.

.. list-table::
   :header-rows: 1

   * - Resource
     - Fixture
     - Docker
   * - :doc:`Postgres <fixtures/postgres>`
     - ``postgres_fixture``
     - Yes
   * - :doc:`Redshift <fixtures/redshift>`
     - ``redshift_fixture``
     - Yes
   * - :doc:`MySQL <fixtures/mysql>`
     - ``mysql_fixture``
     - Yes
   * - :doc:`SQL Server <fixtures/mssql>`
     - ``mssql_fixture``
     - Yes
   * - :doc:`SQLite <fixtures/sqlite>`
     - ``sqlite_fixture``
     - No
   * - :doc:`MongoDB <fixtures/mongo>`
     - ``mongo_fixture``
     - Yes
   * - :doc:`Redis <fixtures/redis>`
     - ``redis_fixture``
     - Yes
   * - :doc:`Moto (AWS) <fixtures/moto>`
     - ``moto_fixture``
     - Yes

New here? Start with :doc:`getting-started/installation` and :doc:`getting-started/quickstart`.

.. note::

   Every code example in this documentation is a real, self-contained test which is run in this
   project's own test suite, under ``tests/docs``.

.. toctree::
   :hidden:
   :caption: Getting started

   getting-started/installation
   getting-started/quickstart

.. toctree::
   :hidden:
   :caption: Fixtures

   fixtures/index
   fixtures/postgres
   fixtures/redshift
   fixtures/mysql
   fixtures/mssql
   fixtures/sqlite
   fixtures/mongo
   fixtures/redis
   fixtures/moto

.. toctree::
   :hidden:
   :caption: Guides

   guides/seeding
   guides/own-connections
   guides/isolation
   guides/parallel

.. toctree::
   :hidden:
   :caption: Configuration

   configuration/index
   configuration/cleanup
   configuration/reference

.. toctree::
   :hidden:
   :caption: Operations

   ci
   container-startup-latency

.. toctree::
   :hidden:
   :caption: Reference

   api
   changelog
   contributing
