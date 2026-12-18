SQL Server
==========

.. code-block:: bash

   pip install "pytest-mock-resources[mssql]"

Basic usage
-----------

``mssql_fixture()`` creates a fixture which yields a SQLAlchemy ``Engine``, connected to a brand new
database on a shared SQL Server container, which is created by the ``sa`` login. It uses the
``pymssql`` driver, which installs without a system ODBC driver.

.. literalinclude:: /../../tests/docs/mssql/test_basic.py
   :language: python

Pass ``session=True`` to yield a ``sqlalchemy.orm.Session`` instead, and list *actions* to populate
the database before each test. See :doc:`../guides/seeding`.

Each test's database is dropped when the fixture's scope ends. See :doc:`../configuration/cleanup`.

Limitations
-----------

* Only synchronous fixtures are supported, since ``pymssql`` has no async counterpart.
* There are no template databases. All actions are performed in each test's database.

The container
-------------

The default image is ``mcr.microsoft.com/mssql/server:2025-latest``, which is published for x86_64
only and needs about 2GB of memory. Select a different image or version using the ``image`` or
``version`` of the config (or ``PMR_MSSQL_IMAGE`` and ``PMR_MSSQL_VERSION``):

.. code-block:: python
   :caption: conftest.py

   import pytest
   from pytest_mock_resources import MssqlConfig

   @pytest.fixture(scope="session")
   def pmr_mssql_config():
       return MssqlConfig(image="mcr.microsoft.com/mssql/server:2019-latest")

A custom ``password`` must meet SQL Server's password complexity policy, or the container will not
start.

.. note::

   PMR reuses whatever server already answers on the configured port (``1533`` by default),
   without checking which image it runs. To test against several SQL Server versions, give each one
   its own port, i.e. ``PMR_MSSQL_PORT=1534``.

Transactions
------------

Commit through SQLAlchemy (``engine.begin()``, ``connection.commit()``, or a session's
``commit()``), rather than by executing a ``COMMIT`` statement. On SQL Server a ``COMMIT``
statement ends the transaction SQLAlchemy opened, so SQLAlchemy's own commit then fails with error
3902 (``The COMMIT TRANSACTION request has no corresponding BEGIN TRANSACTION``).

Related
-------

* :doc:`../guides/own-connections`
* :doc:`../ci`
