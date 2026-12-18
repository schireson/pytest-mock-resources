Redis
=====

.. code-block:: bash

   pip install "pytest-mock-resources[redis]"

Basic usage
-----------

``redis_fixture()`` creates a fixture which yields a ``redis.Redis`` client, connected to its own
database of the Redis container.

.. literalinclude:: /../../tests/docs/redis/test_basic.py
   :language: python

Responses
---------

Values are returned as ``bytes``, as the client does by default. Pass ``decode_responses=True`` to
receive ``str``.

.. literalinclude:: /../../tests/docs/redis/test_decode_responses.py
   :language: python

Connecting yourself
-------------------

Code which creates its own ``Redis`` client needs the credentials of the fixture's database. Every
redis fixture has a companion ``<fixture name>_credentials`` fixture, which provides them:

.. literalinclude:: /../../tests/docs/redis/test_credentials.py
   :language: python

See :doc:`../guides/own-connections` for how the companion fixtures work, and their limits.

Limitations
-----------

* There are no *actions*, and only synchronous fixtures are supported.
* To isolate tests, each test is given one of the container's 16 numbered databases. Running more
  than 16 tests simultaneously (i.e. in parallel) is therefore not supported, and a call to
  ``flushall``, or any other cross-database command, **will** affect other tests. This describes the
  current implementation, which should not be relied upon.

Related
-------

* :doc:`../configuration/index`
* :doc:`../ci`
