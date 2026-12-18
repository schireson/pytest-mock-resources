Postgres
========

.. code-block:: bash

   pip install "pytest-mock-resources[postgres-binary]"  # or `postgres`, or `postgres-async`

Basic usage
-----------

``postgres_fixture()`` creates a fixture which yields a SQLAlchemy ``Engine``, connected to a
brand new database.

.. literalinclude:: /../../tests/docs/postgres/test_engine.py
   :language: python

Sessions
--------

``session=True`` yields a ``sqlalchemy.orm.Session`` instead.

.. literalinclude:: /../../tests/docs/postgres/test_session.py
   :language: python

Populate the database before each test by listing *actions* (here, the declarative ``Base``).
See :doc:`../guides/seeding` for the available actions.

Async
-----

``async_=True`` yields a ``sqlalchemy.ext.asyncio.AsyncEngine``. It connects using ``asyncpg``
(``pip install "pytest-mock-resources[postgres-async]"``), unless ``psycopg`` 3 is installed and
selected on SQLAlchemy 2 (see `Driver`_).

.. literalinclude:: /../../tests/docs/postgres/test_async.py
   :language: python

Combined with ``session=True``, it yields an ``AsyncSession``.

.. literalinclude:: /../../tests/docs/postgres/test_async_session.py
   :language: python

You need ``pytest-asyncio`` (or similar) installed, so that pytest can run the coroutine tests and
the fixture which they receive. Async fixtures need an async driver (``asyncpg``, or ``psycopg``), and
synchronous fixtures cannot use ``asyncpg``, which is inherent to how SQLAlchemy supports them.

Async code which creates its own engine is covered in :doc:`../guides/own-connections`.

Driver
------

The driver is detected from what is installed. With SQLAlchemy 2 and ``psycopg`` (version 3)
installed, ``psycopg`` is used for both synchronous and async fixtures. Otherwise, synchronous
fixtures use ``psycopg2`` and async fixtures use ``asyncpg``. To choose a driver yourself, set the
``drivername`` of the config (see :doc:`../configuration/index`):

.. code-block:: python
   :caption: conftest.py

   import pytest
   from pytest_mock_resources import PostgresConfig

   @pytest.fixture(scope="session")
   def pmr_postgres_config():
       return PostgresConfig(drivername="postgresql+psycopg")  # or whichever driver you require.

Template databases
------------------

Performing setup (creating tables and inserting data) for every test can be slow. By default,
the fixture performs the setup that is safe to share **once per test session**, into a *template
database*, and then each test's database is created as a copy of that template, which
Postgres can do very quickly (see the `Postgres documentation
<https://www.postgresql.org/docs/current/manage-ag-templatedbs.html>`_).

.. literalinclude:: /../../tests/docs/postgres/test_template.py
   :language: python

Actions are performed in the order given. They are either:

Static
   Safe to perform exactly once, in a separate transaction and database from the test's. These
   are ``MetaData`` (and declarative bases), ``Rows``, and ``StaticStatements``.
   ``StaticStatements`` is exactly a ``Statements``, but a sentinel by which *you* assert the
   statements are safe to run once, ahead of time. Prefer it for ordinary ``CREATE`` and
   ``INSERT`` statements.

Dynamic
   Unpredictable, so they are performed in each test's database. These are ``Statements`` (which
   can be any SQL, and so might not be safe to run separately) and functions (which can do
   anything).

.. warning::

   Once a dynamic action is encountered, **every action after it** is also performed dynamically.
   Group all static actions before dynamic ones, or the optimization is lost. Here, ``Base`` is
   created in every test:

   .. code-block:: python

      postgres_fixture(
          Statements("CREATE TABLE ..."),
          Base,
      )

Set ``template_database=False`` if this does not work with your setup, and all actions are performed
in each test's (empty) database instead. ``createdb_template`` chooses the template which the
databases are ultimately created from (``"template1"`` by default).

Temporary tables
~~~~~~~~~~~~~~~~

For synchronous fixtures, actions run in the same transaction which is handed to the test by default
(``actions_share_transaction=True``), so that a ``Statements`` can create a temporary table which
the test then sees. Async fixtures do not share the transaction by default, because of how the
asynchronous SQLAlchemy APIs behave. Set ``actions_share_transaction`` explicitly to choose.

Connecting yourself
-------------------

The ``pmr_postgres_container`` fixture yields the fully resolved config of the running container,
which has everything needed to connect to it directly, for example as an administrator:

.. literalinclude:: /../../tests/docs/postgres/test_container.py
   :language: python

To connect to the *same database* a fixture yields, see :doc:`../guides/own-connections`.

Related
-------

* :doc:`../configuration/index`: image version, port, credentials, and more.
* :doc:`../configuration/cleanup`: when per-test and template databases are dropped.
* :doc:`../guides/parallel`: running with ``pytest-xdist``.
* :doc:`../ci`: running in CI.
