Fixtures
========

Each resource has a ``<resource>_fixture`` function, which creates a fixture. Create as many as you
like, each representing a different instance of that resource (with a different set of tables, say)
that might exist in your system. Under the hood they share a single container, and every test
which uses one receives its own, isolated database.

.. list-table::
   :header-rows: 1
   :widths: 14 22 20 12 12 10 10

   * - Resource
     - Yields
     - Runs on
     - Async
     - Actions
     - Template databases
     - Dropped after each test
   * - :doc:`Postgres <postgres>`
     - ``Engine`` or ``Session``
     - Postgres container
     - Yes
     - Yes
     - Yes
     - Yes
   * - :doc:`Redshift <redshift>`
     - ``Engine`` or ``Session``
     - Postgres container
     - Yes
     - Yes
     - Yes
     - Yes
   * - :doc:`MySQL <mysql>`
     - ``Engine`` or ``Session``
     - MySQL container
     - No
     - Yes
     - No
     - No
   * - :doc:`SQL Server <mssql>`
     - ``Engine`` or ``Session``
     - SQL Server container
     - No
     - Yes
     - No
     - Yes
   * - :doc:`SQLite <sqlite>`
     - ``Engine`` or ``Session``
     - In-memory (no Docker)
     - No
     - Yes
     - No
     - Not applicable
   * - :doc:`MongoDB <mongo>`
     - ``pymongo.Database``
     - Mongo container
     - No
     - No
     - No
     - No
   * - :doc:`Redis <redis>`
     - ``redis.Redis``
     - Redis container
     - No
     - No
     - No
     - No
   * - :doc:`Moto <moto>`
     - ``boto3.Session``-like
     - Moto server container
     - No
     - Yes (S3)
     - No
     - No

Terms used above and throughout:

Actions
   Setup performed before each test, given to the fixture function in order. See
   :doc:`../guides/seeding`.

Template databases
   An optimization (Postgres only) which performs the setup once, then copies it for each test.
   See :ref:`fixtures/postgres:Template databases`.

Dropped after each test
   Whether the per-test database is removed once the test finishes. See
   :doc:`../configuration/cleanup`.

Every fixture accepts a ``scope``, which is passed through to pytest (default ``"function"``).

Relational fixtures
-------------------

Postgres, Redshift, MySQL, SQL Server and SQLite are all built on SQLAlchemy and share their
signature: ``*actions, scope, tables, session, engine_kwargs``, plus the options specific to the
resource. Anything in :doc:`../guides/seeding` and :doc:`../guides/own-connections` therefore applies
to all of them.

* ``session=True`` yields a ``sqlalchemy.orm.Session`` instead of an ``Engine``.
* ``engine_kwargs`` are passed to ``create_engine`` when the engine is created.
* ``tables`` limits which tables the actions create (see :ref:`guides/seeding:Creating only some tables`).
