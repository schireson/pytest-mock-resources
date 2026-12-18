from pymongo import MongoClient

from pytest_mock_resources import mongo_fixture

mongo = mongo_fixture()


def test_create_custom_client(mongo, mongo_credentials):
    client = MongoClient(**mongo_credentials.as_mongo_kwargs())
    collection = client[mongo_credentials.database]["customer"]
    collection.insert_one({"name": "John"})

    # The client we created talks to the same database as the fixture.
    assert mongo["customer"].count_documents({}) == 1
