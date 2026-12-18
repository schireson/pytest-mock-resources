Manually Constructed Engines
============================
Due to the dynamic nature of the creation of the databases themselves, its
non-trivial for a user to know what the connection string, for example, would
be for the database ahead of time. Which makes testing code which manually
constructs its own :class:`sqlalchemy.Engine` objects internally more difficult.

Therefore, generally preferable way to use the fixtures is that you will be yielded
a preconstructed engine pointing at the database to which your test is intended
to run against; and to write your code such that it accepts the engine as a
function/class parameter.

However, this is not always possible for all classes of tests, nor does it help
for code which might already be written with a tightly coupled mechanism for
engine creation.

For (contrived) example:

.. code-block:: python
   :caption: package/entrypoint.py

   import psycopg2
   import sqlalchemy

   def psycopg2_main(**config):
       conn = psycopg2.connect(**config)
       do_the_thing(conn)
       ...

   def sqlalchemy_main(**config):
       conn = sqlalchemy.create_engine(**config)
       do_the_thing(conn)
       ...

As you can see, in order to test these functions, we must pass in valid **credentials**
rather than an engine itself.

Credentials
-----------
The credentials of the (dynamically named) database a fixture is connected to can be derived from
the engine or session the fixture yields, using :code:`Credentials.from_connection`. This also
works for async engines and sessions.

The resulting :class:`Credentials` class has attributes for all the credentials required to connect
to that particular database. Additionally, there are convenience methods specifically meant to
coerce the credentials into a form directly accepted by common connection
mechanisms like :class:`psycopg2.connect` or :class:`sqlalchemy.engine.url.URL`.

.. code-block:: python

   from pytest_mock_resources import (
       postgres_fixture,
       redshift_fixture,
       Credentials,
   )

   from package import entrypoint

   postgres = postgres_fixture()
   redshift = redshift_fixture()

   def test_psycopg2_main_postgres(postgres):
       credentials = Credentials.from_connection(postgres)
       result = entrypoint.psycopg2_main(**credentials.as_psycopg2_kwargs())
       assert result ...

   def test_sqlalchemy_main_postgres(postgres):
       credentials = Credentials.from_connection(postgres)
       result = entrypoint.sqlalchemy_main(credentials.as_url())
       assert result ...

Credentials can also create their own engine, with :code:`credentials.create_engine(**engine_kwargs)`
(or :code:`credentials.create_engine(autocommit=True)`), which is an async engine when the driver is
an async one.

The credentials of an async fixture use the async driver (i.e. :code:`postgresql+asyncpg`). If you need
the credentials of the same database for a synchronous driver, you can replace the driver name:

.. code-block:: python

   import dataclasses

   credentials = dataclasses.replace(Credentials.from_connection(async_engine), drivername="postgresql+psycopg2")

Credentials fixtures
~~~~~~~~~~~~~~~~~~~~
Every fixture also defines a companion :code:`<fixture name>_credentials` fixture. It creates the
fixture's database, and provides its :class:`Credentials`, so the credentials are available without
inspecting (or being attached to) the engine. The fixture itself is then a client of that database.

.. code-block:: python

   from pytest_mock_resources import postgres_fixture

   postgres = postgres_fixture()

   def test_psycopg2_main_postgres(postgres, postgres_credentials):
       result = entrypoint.psycopg2_main(**postgres_credentials.as_psycopg2_kwargs())
       assert result ...

Each fixture has its own, so a :code:`postgres_2 = postgres_fixture()` has a
:code:`postgres_2_credentials`, for a different database. If a fixture of that name already exists, it is left alone, and the companion is not available under that name. The companion is added alongside fixtures defined at the module
level of a test module or :code:`conftest.py`; for fixtures defined elsewhere (i.e. in a class)
derive the credentials with :code:`Credentials.from_connection`.

The credentials of an async fixture (:code:`async_=True`) use the async driver, same as when derived
from its engine.

pmr_credentials
~~~~~~~~~~~~~~~
.. note::

   Deprecated: prefer the credentials fixtures or :code:`Credentials.from_connection`, which do not
   rely on an attribute attached to the object yielded by the fixture.

Each of the fixtures you might create also attaches the same credentials as a :code:`pmr_credentials`
attribute onto the object it yields to the test (for async fixtures, this is on the
:code:`sync_engine` of the yielded async engine). The mongo and redis fixtures also attach it, but
prefer their companion :code:`<fixture name>_credentials` fixtures (see their pages).
