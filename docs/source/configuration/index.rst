Fixture configuration
=====================

Each Docker-based resource can have its configuration (image, version, port, credentials, and so
on) customized, to suit your project and the environment your tests run in.

Each resource has a config class: ``PostgresConfig``, ``RedshiftConfig``, ``MysqlConfig``,
``MssqlConfig``, ``MongoConfig``, ``RedisConfig`` and ``MotoConfig``. Every option is
optional, and each is resolved from the first of the following which specifies it:

#. An **environment variable**, ``PMR_<RESOURCE>_<OPTION>``.
#. The **fixture configuration**, which you write.
#. The **default**.

Environment variables
---------------------

Use these for temporary changes, or for settings which belong to the environment the tests are
run in, rather than to the project.

.. code-block:: bash

   PMR_<RESOURCE>_<OPTION>
   # i.e.
   export PMR_POSTGRES_PORT=54321

``<RESOURCE>`` is the name of the resource (``POSTGRES``, ``MONGO``, ``REDIS``, and so on), and
``<OPTION>`` the name of the option. Every Docker-based resource supports at least ``IMAGE``,
``VERSION``, ``HOST`` and ``PORT``.

A common use is a port conflict. Each container binds a pre-specified port, which we try to make a
non-standard one to avoid conflicts, but they can still happen.

In code
-------

Use this for settings which are an attribute of the *project*. The most common is the ``image``
(or ``version``): if you run Postgres 16 in production, you should not test with our default!

Define a session-scoped fixture named ``pmr_<resource>_config`` which returns the config:

.. code-block:: python
   :caption: conftest.py

   import pytest
   from pytest_mock_resources import PostgresConfig

   @pytest.fixture(scope="session")
   def pmr_postgres_config():
       return PostgresConfig(image="postgres:16", root_database="app")

Factories
~~~~~~~~~

When the config is entirely static, a ``<resource>_config_fixture`` factory produces the fixture
for you. It takes the config's options as keyword arguments, and optionally the fixture ``scope``
(``"session"`` by default):

.. code-block:: python
   :caption: conftest.py

   from pytest_mock_resources import postgres_config_fixture

   pmr_postgres_config = postgres_config_fixture(version="16")

This is equivalent to the fixture above, except that it returns the *resolved* config (see below).
An existing config can also be given as the first argument, with any keyword arguments applied on
top of it.

Version
~~~~~~~

The default image of each resource is built from its ``version``, which is the image's tag. To use a
different version, you need only give that, and not the whole image:

.. code-block:: python

   PostgresConfig(version="16")  # the image is `postgres:16`

or, without code, ``PMR_POSTGRES_VERSION=16``. An explicit ``image`` always takes precedence over
``version``.

Resolved configuration
~~~~~~~~~~~~~~~~~~~~~~

Options you leave unspecified are filled in when the config is *resolved*. The
``pmr_<resource>_container`` fixture yields the resolved config of the running container, including
a dynamically chosen port, if you specified ``port=None``. It is what you should use to connect to the
resource yourself. A config you constructed can be resolved explicitly with ``.resolve()``, which
returns a new config.

.. code-block:: python

   @pytest.fixture
   def my_client(pmr_postgres_container):
       return connect(host=pmr_postgres_container.host, port=pmr_postgres_container.port)

Options
-------

Every Docker-based config has these options:

``image``
   The ``image:tag`` to run. Defaults to the image of the ``version``.

``version``
   The tag of the default image, used when ``image`` is not given.

``host``
   The hostname under which the container's port is reachable. Defaults to ``localhost``, or
   ``host.docker.internal`` where that name resolves (i.e. when tests run inside a container). The
   ``PYTEST_MOCK_RESOURCES_HOST`` environment variable overrides both.

``port``
   The port to publish the container on. ``None`` chooses an unused port at runtime.

``ci_port``
   The port to use instead of ``port`` when the ``CI`` environment variable is ``true`` (which
   most CI services set). It is the resource's standard port, which is where a CI *service
   container* will be listening. See :doc:`../ci`.

``container_args``
   Extra keyword arguments for ``python_on_whales.DockerClient.run``, for flags which are not
   otherwise exposed, such as ``memory``, ``cpus``, ``labels``, or ``platform``. The ports,
   environment, name, and detach and remove flags which PMR manages take precedence.

The remaining options, and the defaults, are specific to each resource. Defaults are not part of the
API, and may change, so specify what you depend on.

.. list-table::
   :header-rows: 1

   * - Resource
     - Default version
     - ``port``
     - ``ci_port``
     - Other options (default)
   * - Postgres
     - ``9.6.10-alpine``
     - 5532
     - 5432
     - ``username`` (``user``), ``password`` (``password``), ``root_database`` (``dev``),
       ``drivername``
   * - Redshift
     - ``9.6.10-alpine``
     - 5532
     - 5432
     - As Postgres
   * - MySQL
     - ``5.6``
     - 3406
     - 3306
     - ``username`` (``root``), ``password`` (``password``), ``root_database`` (``dev``),
       ``drivername`` (``mysql+pymysql``)
   * - SQL Server
     - ``2025-latest``
     - 1533
     - 1433
     - ``username`` (``sa``), ``password`` (``Pmr-Passw0rd``), ``root_database`` (``master``),
       ``drivername`` (``mssql+pymssql``)
   * - MongoDB
     - ``3.6``
     - 28017
     - 27017
     - ``root_database`` (``dev-mongo``)
   * - Redis
     - ``5.0.7``
     - 6380
     - 6379
     - ``decode_responses`` (``False``)
   * - Moto
     - ``4.0.6``
     - 5555
     - (none)
     -

See :doc:`../api` for each config class in detail.
