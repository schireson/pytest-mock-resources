Contributing
============

Prerequisites
-------------

You will need `uv <https://docs.astral.sh/uv/>`_, and Docker for the tests of every Docker-based
fixture.

Getting set up
--------------

See the ``Makefile`` for the common commands. To install the package with all of its extras:

.. code-block:: bash

   make install

and make sure you can run the tests and linters:

.. code-block:: bash

   make test lint

Tests
~~~~~

The package doesn't stop you from running tests in parallel, such as with ``pytest-xdist``, so
``make test`` runs the tests in a few different modes. You can simply run ``pytest``, or a subset,
i.e. ``pytest tests/fixture/sqlite/test_foreign_keys.py``. Tests which need a resource are marked with its name,
so ``pytest -m 'not postgres and not mongo'`` skips them.

Docs
~~~~

The docs are built with Sphinx.

.. code-block:: bash

   make build-docs  # one-time build, into docs/build/html
   # or, from within docs/
   make livehtml  # starts a web server which reloads as you make changes

Every code example in the docs is a real test, under ``tests/docs``, which the docs include with
``literalinclude``. Write examples there, never inline in the ``.rst``, so that they are run by the
test suite (and so cannot go stale). Keep each example file self-contained: a reader should be able
to copy one and run it. The directory of an example determines the marker it gets, in
``tests/docs/conftest.py``.

Need help
---------

Submit an issue!
