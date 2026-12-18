MySQL
=====

.. code-block:: bash

   pip install "pytest-mock-resources[mysql]"

Basic usage
-----------

``mysql_fixture()`` creates a fixture which yields a SQLAlchemy ``Engine``, connected to a brand new
database, using the ``pymysql`` driver.

.. literalinclude:: /../../tests/docs/mysql/test_basic.py
   :language: python

Pass ``session=True`` to yield a ``sqlalchemy.orm.Session`` instead, and list *actions* to populate
the database before each test. See :doc:`../guides/seeding`.

Limitations
-----------

* Only synchronous fixtures are supported.
* There are no template databases. All actions are performed in each test's database.
* A test's database is not currently dropped when the test ends (the container is discarded at the
  end of the session, though).

The container
-------------

The default image is ``mysql:5.6``, which is very old and which Docker cannot run on some machines
(i.e. ARM Macs). Choose the version your project actually uses:

.. code-block:: python
   :caption: conftest.py

   import pytest
   from pytest_mock_resources import MysqlConfig

   @pytest.fixture(scope="session")
   def pmr_mysql_config():
       return MysqlConfig(version="8.0")

or, without code, ``PMR_MYSQL_VERSION=8.0 pytest``. See :doc:`../configuration/index`.

Related
-------

* :doc:`../guides/own-connections`
* :doc:`../ci`
