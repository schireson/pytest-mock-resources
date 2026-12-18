Running tests in parallel
=========================

Plugins like `pytest-xdist <https://pytest-xdist.readthedocs.io>`_ run your tests in several
processes at once. By default, each process would try to start the same container on the same port,
and collide. Enable *multiprocess-safe mode*, and the processes coordinate with a lock file, so that
the container is started once and shared:

.. code-block:: bash

   pytest -n 4 --pmr-multiprocess-safe

or set it for every run:

.. code-block:: ini
   :caption: pytest.ini

   [pytest]
   pmr_multiprocess_safe = true

In this mode, the containers are shut down by the main ``pytest`` process when the whole session
finishes, rather than when each process does. Per-test databases are still isolated (see
:doc:`isolation`), and each process cleans up its own (see :doc:`../configuration/cleanup`).

Things to know
--------------

* Containers which a previous run failed to shut down are cleaned up by the next one, through the lock
  file.
* The :doc:`Redis <../fixtures/redis>` fixture isolates tests with the 16 numbered databases of a
  container, so it supports at most 16 simultaneous tests.
* ``PMR_<RESOURCE>_PORT`` (or the config ``port``) set to ``None`` allocates an unused port for each
  process, and so a separate container per process.
