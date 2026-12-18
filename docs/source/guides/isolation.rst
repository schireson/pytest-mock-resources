Isolation and scope
===================

Tests which share state become order-dependent, and then flaky. The fixtures prevent that by
giving every test its own **resource**, while sharing the expensive **container**.

Containers are shared
---------------------

By default, one container per kind of resource is started the first time a test needs it, and is
reused by every test and fixture of that kind for the rest of the ``pytest`` session. Starting one
can take seconds, so this amortizes the cost.

Resources are not
-----------------

What differs per test is the resource *within* the container:

* Relational fixtures create a new **database**.
* :doc:`Mongo <../fixtures/mongo>` creates a new database, and :doc:`Redis <../fixtures/redis>`
  uses its own numbered database.
* :doc:`Moto <../fixtures/moto>` uses a new fake AWS account.

Two fixtures used by the same test are therefore also distinct from each other. It is safe to
create as many fixtures as you need, to represent as many instances of a resource as exist in your
system, each with its own tables and data.

The exception: container-global state
-------------------------------------

Anything which lives at the level of the container, rather than within a database, **is** shared,
and can leak between tests. The common example is database *users* (roles). If your tests create
or alter them, they can interfere with one another.

If that is a problem for you, you can configure the container fixture to not be
session scoped, so each test gets its own container. It will be drastically slower overall.

.. code-block:: python
   :caption: conftest.py

   import pytest
   from pytest_mock_resources import postgres_container_fixture

   pmr_postgres_container = postgres_container_fixture(scope="function")

Not sharing a container with other runs
---------------------------------------

Each resource's container publishes a fixed port. If a server is already listening there, PMR
reuses it rather than starting its own. That is what makes the container shared within a session,
but it also means two ``pytest`` runs at once (other projects, a watcher, parallel CI jobs on one
host) can end up sharing, and interfering through, the same container.

Set ``port=None`` to have each ``pytest`` session choose an unused port, and so always start its
own container:

.. literalinclude:: /../../tests/docs/isolation/test_dynamic_port.py
   :language: python

``pmr_<resource>_container`` yields the config with the port that was chosen. See
:doc:`../configuration/index` for the other ways to configure a port. Containers started on a
dynamic port still follow the usual :doc:`cleanup <../configuration/cleanup>` rules.

Fixture scope
-------------

The ``scope`` argument of every fixture function is passed to pytest. With ``scope="session"`` (or
``"module"``), the tests in that scope share one database, so one test's changes are visible to the
next. It trades isolation for speed, which can be reasonable for read-only data.

When the databases go away
--------------------------

See :doc:`../configuration/cleanup`.
