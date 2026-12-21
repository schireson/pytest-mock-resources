SQLite
======

``sqlite_fixture`` needs no container, as it uses an in-memory SQLite database, which makes it the
fastest of the relational fixtures. Only ``sqlalchemy`` is required
(``pip install "pytest-mock-resources[sqlalchemy]"``).

Basic usage
-----------

.. literalinclude:: /../../tests/docs/sqlite/test_engine.py
   :language: python

Pass ``session=True`` to yield a ``sqlalchemy.orm.Session`` instead, and list *actions* to populate
the database before each test. See :doc:`../guides/seeding` (whose examples all use SQLite).

As a Postgres stand-in
----------------------

SQLite is also a reasonable stand-in for Postgres in tests, when the code only uses features common
to both (as ORM-heavy code typically does). By default, the fixture extends SQLAlchemy's SQLite
dialect to match Postgres as closely as it can. Pass ``postgres_like=False`` to turn this off.

If a test later needs a feature which only Postgres has, swap ``sqlite_fixture`` for
``postgres_fixture``. You can even do so only for the subset of tests which need it.

We recommend using this only in **tests**, and not in application code.

.. literalinclude:: /../../tests/docs/sqlite/test_stand_in.py
   :language: python

The differences which are smoothed over:

Schemas
   SQLite has no schemas, and would normally raise an error for a table such as
   ``{"schema": "private"}``. Schemas now work, and behave like they do in Postgres. SQLite has no
   notion of a "search path", however, so changing the search path, or referring to a ``public`` table
   as ``public.tablename``, is not supported.

Foreign keys
   SQLite accepts ``FOREIGN KEY`` syntax, but by default does not enforce it. Enforcement is
   turned on, as it is in Postgres.

JSON and JSONB
   Tables using ``sqlalchemy.dialects.postgresql.JSON`` or ``JSONB`` work as they do in Postgres.
   Recent SQLite has JSON support of its own, but this supports a much wider range of versions.

Time zones
   SQLite ignores ``DateTime(timezone=True)``, and so returns naive ``datetime`` objects (which
   behave differently in date math) where Postgres returns timezone-aware ones. The fixture matches
   Postgres: timezone-aware values come back timezone-aware. Like Postgres, it does not actually
   store the time zone.

Other options
-------------

``decimal_warnings=True`` shows the SQLAlchemy warnings about the precision lost by ``Numeric``
columns, which are suppressed by default. SQLAlchemy 2 does not emit them.

Related
-------

* :doc:`../guides/seeding`, :doc:`../guides/own-connections`
