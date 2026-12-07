SQL Server
==========

.. code-block:: python

   from pytest_mock_resources import create_mssql_fixture

   mssql = create_mssql_fixture()

   def test_query(mssql):
       with mssql.connect() as conn:
           ...

Each test gets a new database on a shared SQL Server container, created by the :code:`sa` login.
See :ref:`Database Cleanup` for when those databases are dropped.

The fixture connects with the `pymssql` driver (:code:`pip install "pytest-mock-resources[mssql]"`),
which installs without a system ODBC driver. Only synchronous fixtures are supported, since
`pymssql` has no async counterpart. Template databases (:ref:`Template Databases`) are not
supported.

The container
-------------

The default image is :code:`mcr.microsoft.com/mssql/server:2025-latest`, which is published for
x86_64 only and needs about 2GB of memory. Select a different image with :code:`PMR_MSSQL_IMAGE`
or the :code:`pmr_mssql_config` fixture:

.. code-block:: python

   from pytest_mock_resources import MssqlConfig

   @pytest.fixture(scope='session')
   def pmr_mssql_config():
       return MssqlConfig(image="mcr.microsoft.com/mssql/server:2019-latest")

A custom :code:`password` must meet SQL Server's password complexity policy, or the container
will not start.

.. note::

   PMR reuses whatever server already answers on the configured port (:code:`1533` by default),
   without checking which image it runs. To test against several SQL Server versions, give each
   one its own port, e.g. :code:`PMR_MSSQL_PORT=1534`.

Transactions
------------

Commit through SQLAlchemy (:code:`engine.begin()`, :code:`connection.commit()`, or a session's
:code:`commit()`), rather than by executing a :code:`COMMIT` statement. On SQL Server a
:code:`COMMIT` statement ends the transaction SQLAlchemy opened, so SQLAlchemy's own commit then
fails with error 3902 (:code:`The COMMIT TRANSACTION request has no corresponding BEGIN
TRANSACTION`).
