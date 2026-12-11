Mongo
=====

Users can test MongoDB dependent code using the `mongo_fixture`.

Consider the following example:

.. code-block:: python

    # src/some_module.py

    def insert_into_customer(mongodb_connection):
        collection = mongodb_connection['customer']
        to_insert = {"name": "John", "address": "Highway 37"}
        collection.insert_one(to_insert)

A user can test this as follows:

.. code-block:: python

    # tests/some_test.py

    from pytest_mock_resources import mongo_fixture
    from some_module import insert_into_customer

    mongo = mongo_fixture()

    def test_insert_into_customer(mongo):
        insert_into_customer(mongo)

        collection = mongo['customer']
        returned = collection.find_one()

        assert returned == {"name": "John", "address": "Highway 37"}


Custom Connections
------------------

Every mongo fixture also defines a companion :code:`<fixture name>_credentials` fixture, which provides
the (typed) credentials of the fixture's database, without anything being attached to the fixture's
value. Request it like any other fixture:

.. code-block:: python

    # tests/some_test.py

    from pymongo import MongoClient

    from pytest_mock_resources import mongo_fixture

    mongo = mongo_fixture()


    def test_create_custom_connection(mongo, mongo_credentials):
        client = MongoClient(**mongo_credentials.as_mongo_kwargs())
        db = client[mongo_credentials.database]

        collection = db["customers"]
        to_insert = [
            {"name": "John"},
            {"name": "Viola"},
        ]
        collection.insert_many(to_insert)

        result = collection.find().sort("name")
        returned = [row for row in result]

        assert returned == to_insert

The companion is added alongside the fixture, so it is available for fixtures defined at the module
level of a test module or :code:`conftest.py`. Each fixture has its own: a :code:`mongo_2 = mongo_fixture()`
has a :code:`mongo_2_credentials`. If a fixture of that name already exists, it is left alone, and the companion is not available under that name.

.. note::

   The :code:`pmr_credentials` attribute of the yielded database is deprecated in favor of the
   companion fixture.
