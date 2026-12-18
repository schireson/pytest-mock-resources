Container startup latency
=========================

The first test which needs a resource waits for its container to start, and by default each
``pytest`` invocation kills the containers it started when it finishes. That is a delay you pay
on every run, and it is annoying when running only a few tests at a time. Postgres takes a second or
two to start. Mongo can take up to thirty.

The ``pmr`` command starts the container ahead of time, and leaves it running. Tests then find it
and connect immediately, and never kill it.

.. code-block:: bash

   $ pmr postgres
   711f5d5a86896bb4eb76813af4fb6616aee0eff817cdec6ebaf4daa0e9995441

The available resources are ``postgres`` (also used by Redshift), ``mysql``, ``mssql``, ``mongo``,
``redis`` and ``moto``. Choose the image with the same configuration as your tests use, i.e.
``PMR_POSTGRES_IMAGE`` or ``PMR_POSTGRES_VERSION``. The command reads only environment variables, not
your fixture config, and tests reuse whatever is listening on the port whatever its image, so keep
them in agreement:

.. code-block:: bash

   $ PMR_POSTGRES_VERSION=16 pmr postgres

Check on it with ``docker ps``:

.. code-block:: text

   CONTAINER ID   IMAGE         COMMAND                  CREATED          STATUS          PORTS                    NAMES
   711f5d5a8689   postgres:16   "docker-entrypoint.s…"   16 seconds ago   Up 15 seconds   0.0.0.0:5532->5432/tcp   pmr_postgres_5532

and stop it whenever you like:

.. code-block:: bash

   $ pmr --stop postgres
   711f5d5a86896bb4eb76813af4fb6616aee0eff817cdec6ebaf4daa0e9995441

Alternatively, ``pmr_cleanup_container = false`` leaves the containers which *pytest* started
running, without the ``pmr`` command. See :doc:`configuration/cleanup`.

.. note::

   The per-test databases are dropped by default, so a long-lived container does not accumulate them.
   See :doc:`configuration/cleanup`.
