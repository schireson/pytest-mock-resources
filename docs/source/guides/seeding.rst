Seeding databases
=================

An empty database is rarely useful. You need to create tables and, often, insert some data before
your test can do anything. The relational fixtures (:doc:`Postgres <../fixtures/postgres>`,
:doc:`Redshift <../fixtures/redshift>`, :doc:`MySQL <../fixtures/mysql>`,
:doc:`SQL Server <../fixtures/mssql>` and :doc:`SQLite <../fixtures/sqlite>`) take any number of
**actions**, which are performed in order, before the test begins:

.. code-block:: python

   db = sqlite_fixture(Base, Rows(...), Statements("..."), my_function)

The examples on this page use SQLite, so that they run anywhere without Docker. Every one of them
works the same way with any of the other relational fixtures.

Models and metadata
-------------------

The most direct way to create all the tables your code depends on, **particularly** if you already
define SQLAlchemy models, is to give the declarative base (or its ``MetaData``) as an action.

.. literalinclude:: /../../tests/docs/seeding/test_models.py
   :language: python

If your metadata is split, pass as many declarative bases or ``MetaData`` objects as you need.

Even if your application code doesn't use SQLAlchemy models, defining them for your tests can be
very valuable for maintaining and testing your DDL.

.. tip::

   Starting a project which needs a SQL database? We highly recommend SQLAlchemy together with
   `alembic <https://alembic.sqlalchemy.org/en/latest/>`_ to create and maintain your DDL.
   Working with existing DDL? `sqlacodegen <https://github.com/agronholm/sqlacodegen>`_ can generate
   the models from it.

Rows
----

``Rows`` inserts the given model instances, so you can pre-populate the database.

.. literalinclude:: /../../tests/docs/seeding/test_rows.py
   :language: python

``Rows`` finds the metadata its models belong to, and treats it as though it had been given
immediately before the ``Rows``. The ``Base`` therefore does not need to be listed too.

Statements
----------

``Statements`` executes arbitrary SQL before the test. It accepts strings, as well as SQLAlchemy
constructs such as ``text()``, ``select``, ``insert`` and DDL.

.. literalinclude:: /../../tests/docs/seeding/test_statements.py
   :language: python

``StaticStatements`` is identical, but asserts that the statements are safe to run once, ahead of
time, which lets :ref:`Postgres <fixtures/postgres:Template databases>` reuse the result for every
test. Prefer it for ordinary ``CREATE`` and ``INSERT`` statements, and use ``Statements`` for
anything which must happen in each test's own transaction, such as creating temporary tables.

Functions
---------

When ``Rows`` and ``Statements`` are not dynamic enough, any callable can be an action. It receives
a single argument: the same object which the test receives. That is a ``Session`` if the fixture
has ``session=True``, and an ``Engine`` otherwise.

.. literalinclude:: /../../tests/docs/seeding/test_functions.py
   :language: python

Creating only some tables
-------------------------

By default every table of the given metadata is created for each test. If you have many tables,
this can dominate your test time (one of our databases has more than a thousand, which took about
five seconds per test). ``tables`` limits the ones which are created, and documents which tables
the code under test depends on.

.. literalinclude:: /../../tests/docs/seeding/test_tables.py
   :language: python

``tables`` accepts a list of any of:

* Declarative model classes, or SQLAlchemy ``Table`` objects
* Exact table names
* Glob patterns. These tend to be shorter and easier to read than regular expressions, in particular
  with schemas, where fully qualified names contain a ``.``: ``"schema.*"`` (all tables of a schema),
  ``"category_*"`` (a prefix), or ``"*_category"`` (a suffix).

Order matters
-------------

Actions run in the order given, so each one can depend on the ones before it: create the tables
before inserting rows into them. With :doc:`Postgres <../fixtures/postgres>` the order also determines
how much setup can be shared between tests; see :ref:`fixtures/postgres:Template databases`.
