Installation
============

.. code-block:: bash

   pip install "pytest-mock-resources"

The package itself is a pytest plugin. Its only required dependencies are ``pytest``,
``sqlalchemy`` and ``typing_extensions``. The fixture for each resource also needs a client for that
resource, and (for all but SQLite) the ability to manage Docker containers. Both are provided by
*extras*.

Extras
------

.. list-table::
   :header-rows: 1

   * - Extra
     - Installs
     - For
   * - ``docker``
     - ``python-on-whales``, ``filelock``
     - Managing containers. Included by each of the extras below.
   * - ``sqlalchemy``
     - ``sqlalchemy``
     - SQLite and every other relational fixture.
   * - ``postgres``, ``postgres-binary``
     - ``psycopg2`` or ``psycopg2-binary``
     - :doc:`../fixtures/postgres`
   * - ``postgres-async``
     - ``asyncpg``
     - Async :doc:`../fixtures/postgres` fixtures.
   * - ``redshift``
     - ``boto3``, ``moto``, ``sqlglot``
     - :doc:`../fixtures/redshift`
   * - ``mysql``
     - ``pymysql``
     - :doc:`../fixtures/mysql`
   * - ``mssql``
     - ``pymssql``
     - :doc:`../fixtures/mssql`
   * - ``mongo``
     - ``pymongo``
     - :doc:`../fixtures/mongo`
   * - ``redis``
     - ``redis``
     - :doc:`../fixtures/redis`
   * - ``moto``
     - ``boto3``
     - :doc:`../fixtures/moto`

.. code-block:: bash

   pip install "pytest-mock-resources[postgres-binary,mongo]"

.. note::

   The extras which install a driver or client are a convenience. Your project already depends on
   the driver it actually uses (i.e. ``psycopg2``), so we recommend depending on it directly and
   installing only ``docker`` and ``sqlalchemy``, rather than letting the extra choose a version for
   you.

Docker
------

Every fixture except SQLite runs its resource in a Docker container, so Docker must be installed and
running:

* `macOS <https://docs.docker.com/docker-for-mac/install/>`_
* `Linux <https://docs.docker.com/install/>`_
* `Windows <https://docs.docker.com/docker-for-windows/install/>`_

``pytest`` then starts and stops any necessary containers itself. By default, each container is
started once per ``pytest`` invocation, and killed at the end of it. See
:doc:`../container-startup-latency` to avoid paying that startup on every run.

Docker-compatible clients
~~~~~~~~~~~~~~~~~~~~~~~~~

Docker-alike clients which have a Docker-compatible CLI, namely ``podman`` and ``nerdctl``, can be
used instead. Unless one is selected, the first of ``docker``, ``podman`` and ``nerdctl`` found on
your ``PATH`` is used.

Select one with the first of these which is set:

* The ``PMR_DOCKER_CLIENT`` environment variable, for choices specific to an environment.
* The ``--pmr-docker-client`` command line option, for ad-hoc choices.
* The ``pmr_docker_client`` ini setting, to default all users of the project.

.. code-block:: ini
   :caption: pytest.ini

   [pytest]
   pmr_docker_client = podman
