Running in CI
=============

Locally, ``pytest`` starts containers on Docker and connects to them on ``localhost``. Whether that
works in CI depends on whether your CI service gives your tests access to a Docker daemon.

Two environment details matter everywhere:

* When ``CI=true`` (set by most CI services), each container binds its standard port (its
  ``ci_port``, i.e. ``5432`` for Postgres) instead of the non-standard one used locally.
* If something already answers on that port, **PMR uses it** rather than starting a container. That
  is how *service containers*, which the CI service starts for you, work with these fixtures.

GitHub Actions
--------------

GitHub-hosted Ubuntu runners have Docker, so no setup is needed. Install your dependencies and run
``pytest``:

.. code-block:: yaml
   :caption: .github/workflows/test.yml

   name: Test

   on:
     pull_request:
     push:
       branches: [main]

   jobs:
     test:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4

         - uses: astral-sh/setup-uv@v5
           with:
             python-version: "3.12"

         - run: uv sync --extra postgres-binary
         - run: uv run pytest

Service containers
~~~~~~~~~~~~~~~~~~

To have GitHub start the container before your steps (so the tests don't wait for it), declare it as
a service on PMR's standard port, with the credentials which PMR is configured to use. The
defaults are ``user``, ``password`` and database ``dev`` for Postgres; use the same values as your
:doc:`config <configuration/index>`.

.. code-block:: yaml

   jobs:
     test:
       runs-on: ubuntu-latest
       services:
         postgres:
           image: postgres:16
           env:
             POSTGRES_DB: dev
             POSTGRES_USER: user
             POSTGRES_PASSWORD: password
           ports:
             - 5432:5432
           options: >-
             --health-cmd pg_isready
             --health-interval 5s
             --health-retries 10

Use a service which matches the image of your ``pmr_<resource>_config``, as PMR does not check
which image answers on the port.

If the job itself runs in a container (``container:``), the services are reachable by their
service name rather than ``localhost``. Set ``PYTEST_MOCK_RESOURCES_HOST`` to it, i.e.
``PYTEST_MOCK_RESOURCES_HOST: postgres``.

GitLab
------

GitLab jobs use Docker-in-Docker, through the ``docker:dind`` service. The job needs the Docker client,
a ``DOCKER_HOST`` which points at the service, and ``PYTEST_MOCK_RESOURCES_HOST`` so that the tests
connect to the containers on the service's host, and not on ``localhost``:

.. code-block:: yaml
   :caption: .gitlab-ci.yml

   services:
     - docker:dind

   variables:
     DOCKER_TLS_CERTDIR: ""

   stages:
     - testing

   testing-job:
     image: python:3.12-slim  # Use a python version which matches your project
     stage: testing
     variables:
       DOCKER_HOST: tcp://docker:2375
       PYTEST_MOCK_RESOURCES_HOST: docker
     before_script:
       - apt-get update && apt-get install -y wget libpq-dev gcc
       - wget -O get-docker.sh https://get.docker.com
       - chmod +x get-docker.sh && ./get-docker.sh
     script:
       - pip install -r requirements.txt
       - pytest -x tests

CircleCI
--------

The simplest option is the ``machine`` executor, which has Docker available directly, and so needs
no extra setup, just like :ref:`GitHub Actions <ci:GitHub Actions>`:

.. code-block:: yaml
   :caption: .circleci/config.yml

   version: 2.1

   jobs:
     test:
       machine:
         image: ubuntu-2204:current
       steps:
         - checkout
         - run: pip install -r requirements.txt
         - run: pytest

The ``docker`` executor does not give your job access to Docker directly. Instead, declare each
resource as a *service container* beside your job's image, on its standard port, as described
above:

.. code-block:: yaml

   jobs:
     test:
       docker:
         - image: cimg/python:3.12
         - image: postgres:16
           environment:
             POSTGRES_DB: dev
             POSTGRES_USER: user
             POSTGRES_PASSWORD: password

The service images and settings for each resource are:

.. list-table::
   :header-rows: 1
   :widths: 20 30 50

   * - Resource
     - Image
     - Environment (matching the defaults)
   * - Postgres, Redshift
     - ``postgres:<version>``
     - ``POSTGRES_DB: dev``, ``POSTGRES_USER: user``, ``POSTGRES_PASSWORD: password``
   * - MySQL
     - ``mysql:<version>``
     - ``MYSQL_DATABASE: dev``, ``MYSQL_ROOT_PASSWORD: password``
   * - SQL Server
     - ``mcr.microsoft.com/mssql/server:<version>``
     - ``ACCEPT_EULA: "Y"``, ``MSSQL_SA_PASSWORD: Pmr-Passw0rd`` (must match ``MssqlConfig``'s
       ``password``)
   * - Mongo
     - ``mongo:<version>``
     - (none)
   * - Redis
     - ``redis:<version>``
     - (none)

Troubleshooting
---------------

``ContainerCheckFailed: Unable to connect to [...] test container``
   PMR neither found a server on the expected port nor managed to start one. In CI, check that Docker
   is available to your job, or that the service container is declared with the port, image, and
   credentials of your config. The message shows the config which PMR tried to connect with.
