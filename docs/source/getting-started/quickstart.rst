Quickstart
==========

Say you have code which can only be tested by running real queries:

.. literalinclude:: /../../tests/docs/quickstart/test_quickstart.py
   :language: python

``postgres_fixture(...)`` **creates a fixture**, which you assign to a name, here ``pg``. Any test
which accepts an argument of that name receives a SQLAlchemy ``Session`` (because of
``session=True``; the default is an ``Engine``) connected to a database which:

* is brand new for each test, so tests cannot affect one another (see :doc:`../guides/isolation`),
* already contains every table defined on ``Base``, because it was given as an *action*
  (see :doc:`../guides/seeding`).

If you are not familiar with pytest fixtures, read about them in the
`pytest documentation <https://docs.pytest.org/en/latest/how-to/fixtures.html>`_.

What happens when it runs
-------------------------

#. The first test to need Postgres starts one container, for the whole ``pytest`` session.
#. Each test gets its own database within that container, created for it and (by default) dropped
   once it is done. See :doc:`../configuration/cleanup`.
#. At the end of the session the container is killed.

Fixtures can be defined in the test module which uses them, or in a ``conftest.py`` to share them
among modules.

Where to next
-------------

* The page for the resource you use, under :doc:`../fixtures/index`.
* :doc:`../guides/seeding`, to populate tables and data before each test.
* :doc:`../ci`, to run on your CI service.
* :doc:`../configuration/index`, to choose image versions, ports and more.
