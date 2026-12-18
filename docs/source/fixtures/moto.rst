Moto
====

.. code-block:: bash

   pip install "pytest-mock-resources[moto]"

``moto_fixture`` tests AWS-dependent code against a `moto <https://docs.getmoto.org>`_ server
running in a container.

Basic usage
-----------

The fixture yields an object which acts like a ``boto3.Session``. Call ``.client(...)`` or
``.resource(...)`` on it.

.. literalinclude:: /../../tests/docs/moto/test_basic.py
   :language: python

Each test uses a different (fake) AWS account. Two ``moto_fixture`` fixtures, even in the same test,
are distinct accounts, and so never share state.

Actions
-------

Like the actions of the relational fixtures, moto actions create objects in the fake AWS account
*before* the test begins.

S3
~~

``S3Bucket`` and ``S3Object`` create buckets and the objects within them. ``bucket.object(...)`` is
shorthand for an ``S3Object`` of that bucket.

.. literalinclude:: /../../tests/docs/moto/test_s3_actions.py
   :language: python

Only S3 is supported currently. Feedback on other kinds of objects is welcome; the current set is
motivated by our own use.

Connecting yourself
-------------------

A boto3 client created directly, instead of through the object handed to your test, targets the
real AWS unless it is given the fake account's credentials, from ``pmr_credentials``:

.. literalinclude:: /../../tests/docs/moto/test_credentials.py
   :language: python

Debugging
---------

While the container is running, the moto dashboard is available for inspecting its state, by default
at ``http://localhost:5555/moto-api/#``. The exact URL depends on your host and port configuration.

Related
-------

* :doc:`../configuration/index`
* :doc:`../ci`
* :doc:`redshift`, whose ``COPY`` and ``UNLOAD`` emulation uses ``moto`` in-process instead.
