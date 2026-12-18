Redshift
========

.. code-block:: bash

   pip install "pytest-mock-resources[redshift]" "moto<5"

The ``[redshift]`` extra does not bound ``moto``, but the ``COPY`` and ``UNLOAD`` example below uses
``moto.mock_s3``, which was removed in Moto 5. Pin ``moto<5`` as above to run it.

``redshift_fixture`` yields the same kind of ``Engine`` (or ``Session``, with ``session=True``) as
:doc:`postgres`, and accepts the same options, including ``async_=True``. It runs on a **Postgres**
container, and then reintroduces approximations of Redshift's behavior.

.. literalinclude:: /../../tests/docs/redshift/test_basic.py
   :language: python

This is an approximation, and not a Redshift cluster. Treat it as a fast check that your SQL is
valid and does what you expect, and not as a guarantee of how Redshift itself behaves.

What is emulated
----------------

Table attributes
   ``DISTKEY``, ``SORTKEY`` and ``DISTSTYLE`` clauses are stripped from ``CREATE TABLE`` statements
   (including in raw SQL), as Postgres does not understand them.

Functions
   Redshift functions which Postgres does not have are defined for you: ``DATEADD``, ``DATE_ADD``,
   ``DATEDIFF``, ``CONVERT_TIMEZONE``, ``LEN``, ``LEFT``, ``RIGHT``, ``MEDIAN`` and ``LISTAGG``.

   .. literalinclude:: /../../tests/docs/redshift/test_functions.py
      :language: python

   Note that ``LISTAGG ... WITHIN GROUP (ORDER BY ...)`` is not supported, only the plain
   ``LISTAGG(column, delimiter)`` form.

``COPY`` and ``UNLOAD``
   Loading from and exporting to S3 is emulated (see below).

COPY and UNLOAD
---------------

``COPY`` and ``UNLOAD`` work on the engine or session the fixture yields, and on code which creates
its own connection with ``sqlalchemy.create_engine`` or ``psycopg2.connect``, because the fixture
patches both for the duration of the test. Use ``moto`` (here, ``moto.mock_s3``, from ``moto<5``) so
that the S3 side of the command reaches a fake S3.

.. literalinclude:: /../../tests/docs/redshift/test_copy_unload.py
   :language: python

The emulation supports only a subset of the commands:

* Credentials must be given as ``'aws_access_key_id=...;aws_secret_access_key=...'``. IAM roles are
  not supported.
* ``COPY`` reads ``CSV`` (comma delimited) or, otherwise, ``|`` delimited files, and expects
  the first line of the file to be a header.
* ``UNLOAD`` accepts ``GZIP`` and ``DELIMITER``, and writes a header line. The query may be quoted
  (``UNLOAD ('SELECT ...')``) as for Redshift itself, or given unquoted.

Related
-------

* :doc:`postgres`: sessions, async, template databases and connecting yourself all work the same.
* :doc:`../guides/seeding`, :doc:`../guides/own-connections`
* :doc:`../configuration/cleanup`
