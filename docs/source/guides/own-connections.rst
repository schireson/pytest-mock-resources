Code that creates its own connections
=====================================

The best way to use a fixture is to write your code so that it accepts the engine, session or
client as a parameter, and to have the test pass in the fixture. Sometimes you can't. The code
might create its own connection internally, or you might be testing an entrypoint:

.. code-block:: python

   def psycopg2_main(**config):
       conn = psycopg2.connect(**config)
       ...

   def sqlalchemy_main(url):
       engine = sqlalchemy.create_engine(url)
       ...

Each test's database is created dynamically, so you can't know its name, and therefore its
connection string, ahead of time. To test such code, you pass it the fixture's **credentials**.

Credentials fixtures
--------------------

Every fixture also defines a *companion* fixture named ``<fixture name>_credentials``, which
provides the credentials of the database the fixture is connected to. A fixture named ``postgres``
has a ``postgres_credentials``. Request it like any other fixture, alongside the fixture itself.

.. literalinclude:: /../../tests/docs/credentials/test_own_connections.py
   :language: python
   :end-before: def test_with_credentials_derived_from_the_engine

For the relational fixtures, the credentials are a :class:`~pytest_mock_resources.creds.Credentials`, which has
the attributes needed to connect, and convenience methods which convert them to what common
libraries accept:

* ``as_url()`` and ``as_sqlalchemy_url()``, for a connection URL.
* ``as_psycopg2_kwargs()``, for ``psycopg2.connect``.
* ``create_engine()``, which creates an engine for the database (an async engine, if the driver
  is an async one).

The credentials of other resources have the methods which suit them:
``as_mongo_kwargs()`` (see :doc:`../fixtures/mongo`), ``as_redis_kwargs()`` (see
:doc:`../fixtures/redis`), and, for :doc:`Moto <../fixtures/moto>`, ``pmr_credentials.as_kwargs()``.

How companions work
~~~~~~~~~~~~~~~~~~~

* Each fixture has its own, so a second fixture ``postgres_2 = postgres_fixture()`` has a
  ``postgres_2_credentials``, for its own different database.
* The companion is added next to the fixture, so it exists for fixtures defined at the top level of a
  test module or ``conftest.py``. For a fixture defined elsewhere, such as in a class, derive the
  credentials from its engine, as below.
* If a fixture of that name already exists, it is left alone, and the companion is not available
  under that name.
* The credentials of an async fixture use its async driver (i.e. ``postgresql+asyncpg``).

Deriving credentials from a connection
--------------------------------------

``Credentials.from_connection`` derives the credentials from an existing engine or session,
including async ones. It works for fixtures defined anywhere.

.. literalinclude:: /../../tests/docs/credentials/test_own_connections.py
   :language: python
   :pyobject: test_with_credentials_derived_from_the_engine

The credentials of an async fixture use the async driver. For the same database with a synchronous
driver, replace the driver name:

.. code-block:: python

   import dataclasses

   sync_credentials = dataclasses.replace(
       Credentials.from_connection(async_engine), drivername="postgresql+psycopg2"
   )

Deprecated: ``pmr_credentials``
-------------------------------

.. note::

   Deprecated. Fixtures used to attach their credentials as a ``pmr_credentials`` attribute to the object they
   yield (to the ``sync_engine`` of an async engine). Prefer the credentials fixtures or
   ``Credentials.from_connection``, which don't depend on an attribute of the yielded object. The
   exception is Moto, whose ``pmr_credentials`` has no companion fixture yet.
