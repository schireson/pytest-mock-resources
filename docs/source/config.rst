Config
------

In order to support various projects and environments in which tests might be run, each docker-based
fixture has the ability to customize its default configuration.

The precedence of the available config mechanisms follow the order:

* Environment variables
* Fixture Configuration
* Default Configuration


Environment Variables
~~~~~~~~~~~~~~~~~~~~~

In general we would only recommend use of the environment variable config for temporary
changes to a value, or for configuration that is specific to the environment in which it is being run.

A common use case for this mechanism is local port conflicts. When a container is started up,
we bind to a pre-specified port for that resource kind. We (attempt to) avoid conflicts
by binding to a non-standard port for that resource by default, but conflicts can still happen

All configuration options for the given resource are available under env vars named in the pattern:

.. code-block:: bash

   PMR_{RESOURCE}_{CONFIG}
   # e.x.
   export PMR_POSTGRES_PORT=54321

Resource is the name of the resource, i.e. POSTGRES, MONGO, REDIS, etc

CONFIG is the name of the config name. Every container will support at **least**: IMAGE, HOST, PORT, and CI_PORT.


Fixture Configuration
~~~~~~~~~~~~~~~~~~~~~

In general, we recommend fixture configuration for persistent configuration that is an attribute
of the project itself, rather than the environment in which the project is being run.

The most common example of this will be :code:`image`. If you're running postgres:8.0.0 in production,
you should not be testing with our default image version! Other resource-specific configurations,
such as :code:`root_database`, might also be typical uses of this mechanism.

Here, the pattern is by defining a fixture in the following pattern:

.. code-block:: python

   @pytest.fixture(scope='session')
   def pmr_{resource}_config():
       return {Resource}Config(...options...)

I.e. :code:`pmr_postgres_config`, returning a :class:`PostgresConfig` type. might look like

.. code-block:: python
   :caption: conftest.py

   import pytest
   from pytest_mock_resources import PostgresConfig

   @pytest.fixture(scope='session')
   def pmr_postgres_config():
       return PostgresConfig(image='postgres:11.0.0')

Fixture factories
~~~~~~~~~~~~~~~~~

When the config is entirely static, the fixture can instead be produced by the
:code:`<resource>_config_fixture` factory, which takes the config's options as keyword
arguments (and, optionally, the fixture :code:`scope`, which defaults to :code:`"session"`):

.. code-block:: python
   :caption: conftest.py

   from pytest_mock_resources import postgres_config_fixture

   pmr_postgres_config = postgres_config_fixture(version='16')

This is equivalent to the :code:`pmr_postgres_config` fixture definition above, except that the
factory returns the *resolved* config (see `Resolved Configuration`_). An existing config instance can
also be given as the first argument, with any keyword arguments applied on top of it.

Version
~~~~~~~

Each docker-based resource's default image is built from a :code:`version` (i.e. the image tag), so
to use a different version of a resource you need only specify that, rather than the whole image:

.. code-block:: python
   :caption: conftest.py

   import pytest
   from pytest_mock_resources import PostgresConfig

   @pytest.fixture(scope='session')
   def pmr_postgres_config():
       return PostgresConfig(version='16')

The same can be done without code (or for all of your projects), by way of the
:code:`PMR_<RESOURCE>_VERSION` environment variable, i.e. :code:`PMR_POSTGRES_VERSION=16`.

An explicitly specified :code:`image` always takes precedence over the :code:`version`.

Resolved Configuration
~~~~~~~~~~~~~~~~~~~~~~

The options you leave unspecified are filled in with defaults (and any :code:`PMR_<RESOURCE>_<OPTION>`
environment variables) when the config is *resolved*. The :code:`pmr_<resource>_container` fixture
yields the resolved config (including, if you specified :code:`port=None`, the dynamically chosen
port), which is what you should use to connect to the resource yourself. A config you constructed
yourself can also be resolved explicitly with :code:`.resolve()`, which returns a new config.

.. code-block:: python

   @pytest.fixture
   def my_client(pmr_postgres_container):
       return connect(host=pmr_postgres_container.host, port=pmr_postgres_container.port)

Default Configuration
~~~~~~~~~~~~~~~~~~~~~

Default configuration uses the same mechanism (i.e. fixture configuration) as you might, to
pre-specify the default options, so that the plugin can usually be used as-is with no
configuration.

The configuration defaults should not be assumed to be static/part of the API (and typically
changes should be irrelevant to most users).

See the :ref:`api` docs for details on the current defaults.
