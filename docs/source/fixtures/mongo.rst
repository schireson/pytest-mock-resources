MongoDB
=======

.. code-block:: bash

   pip install "pytest-mock-resources[mongo]"

Basic usage
-----------

``mongo_fixture()`` creates a fixture which yields a ``pymongo.database.Database``, for a brand new
database.

.. literalinclude:: /../../tests/docs/mongo/test_basic.py
   :language: python

Connecting yourself
-------------------

Code which creates its own ``MongoClient`` needs the credentials of the fixture's database. Every
mongo fixture has a companion ``<fixture name>_credentials`` fixture, which provides them:

.. literalinclude:: /../../tests/docs/mongo/test_credentials.py
   :language: python

See :doc:`../guides/own-connections` for how the companion fixtures work, and their limits.

Limitations
-----------

* There are no *actions*. Populate the database from your test, or from a fixture of your own.
* Only synchronous fixtures are supported.
* Mongo takes a while to start, so consider :doc:`../container-startup-latency`.

Related
-------

* :doc:`../configuration/index`
* :doc:`../ci`
