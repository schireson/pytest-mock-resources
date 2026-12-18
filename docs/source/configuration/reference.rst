Settings reference
==================

Every setting which controls ``pytest-mock-resources``, in one place.

pytest options
--------------

.. list-table::
   :header-rows: 1
   :widths: 22 24 14 40

   * - ini setting
     - Command line
     - Default
     - Purpose
   * - ``pmr_docker_client``
     - ``--pmr-docker-client``
     - first found
     - ``docker``, ``podman`` or ``nerdctl``. See :doc:`../getting-started/installation`.
   * - ``pmr_cleanup_databases``
     - ``--pmr-cleanup-databases``, ``--no-pmr-cleanup-databases``
     - ``true``
     - Drop each test's database after it finishes. See :doc:`cleanup`.
   * - ``pmr_cleanup_container``
     - ``--pmr-cleanup-container``, ``--no-pmr-cleanup-container``
     - ``true``
     - Kill containers at the end of the session. See :doc:`cleanup`.
   * - ``pmr_multiprocess_safe``
     - ``--pmr-multiprocess-safe``
     - ``false``
     - Coordinate containers among parallel processes. See :doc:`../guides/parallel`.

Environment variables
---------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Variable
     - Purpose
   * - ``PMR_<RESOURCE>_<OPTION>``
     - Any option of a resource's config, i.e. ``PMR_POSTGRES_PORT``, ``PMR_REDIS_VERSION``,
       ``PMR_MSSQL_IMAGE``. Takes precedence over the fixture's config. See :doc:`index`.
   * - ``PMR_DOCKER_CLIENT``
     - Same as ``pmr_docker_client``, and takes precedence over it.
   * - ``PYTEST_MOCK_RESOURCES_HOST``
     - The hostname of the containers, for when Docker is not on ``localhost``. See :doc:`../ci`.
   * - ``CI``
     - When ``true``, each container uses its ``ci_port``. Most CI services set it.
