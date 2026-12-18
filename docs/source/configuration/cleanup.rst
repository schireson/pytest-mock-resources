Cleanup
=======

There are two kinds of things which are cleaned up: the **databases** each test creates, and the
**containers** which they live in.

Databases
---------

Each Postgres, Redshift and SQL Server fixture creates a new database for every test. By default,
that database is dropped when the fixture's scope ends, including when the test failed.

* Any connection still open to a database is terminated (rolled back, for SQL Server) before it is
  dropped.
* A database which is already gone is ignored.
* If a database cannot be dropped, a ``DatabaseDropWarning`` naming it is emitted, and the remaining
  fixtures are still cleaned up.
* Only databases created by PMR are dropped.

The **template databases** of :ref:`Postgres <fixtures/postgres:Template databases>`
(``pmr_template_pg_<uuid>``) are dropped as well. Each ``pytest`` process creates its own, so each
drops only its own. They are dropped when the container fixture ends, after every fixture which
uses the container has finished, which for the default session-scoped container is the end of the
session. A template you name yourself with ``createdb_template`` is left alone, and templates left
behind by a ``pytest`` process which was killed are not dropped.

Changing the behavior
~~~~~~~~~~~~~~~~~~~~~

The first of these which is set is used:

#. The ``cleanup_databases`` argument of a fixture, e.g. ``postgres_fixture(cleanup_databases=False)``.
   Use it to change a single fixture.
#. The ``--pmr-cleanup-databases`` or ``--no-pmr-cleanup-databases`` command line option. Use it for
   ad-hoc changes.
#. The ``pmr_cleanup_databases`` ini setting. Use it to change the default for all users.
#. The default: databases are dropped.

.. code-block:: ini
   :caption: pytest.ini

   [pytest]
   pmr_cleanup_databases = false

Keeping the databases is useful for inspecting what a failed test left behind, in combination with
keeping the container alive (see :doc:`../container-startup-latency`).

Containers
----------

By default, every container PMR started is killed at the end of the ``pytest`` session, even if
tests failed. This is independent of the database cleanup above. To leave them running, set the
``pmr_cleanup_container`` ini setting to ``false``, or pass ``--no-pmr-cleanup-container``:

.. code-block:: ini
   :caption: pytest.ini

   [pytest]
   pmr_cleanup_container = false

The ``--pmr-cleanup-container`` and ``--no-pmr-cleanup-container`` flags take precedence over the
ini setting.

The next run then reuses the running container instead of starting a new one. Containers started
with the ``pmr`` command (see :doc:`../container-startup-latency`) are never killed by ``pytest``.

When running in parallel with :doc:`../guides/parallel`, the main ``pytest`` process kills the
containers once at the end, regardless of this setting's value in the workers.
