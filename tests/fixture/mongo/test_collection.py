from pytest_mock_resources import mongo_fixture

mongo = mongo_fixture()


def test_basic_mongo_fixture(mongo):
    collections = mongo.list_collection_names()
    assert collections == []


def test_collection_exists(mongo):
    collection = mongo["customers"]
    to_insert = {"name": "John", "address": "Highway 37"}
    collection.insert_one(to_insert)
    collections = mongo.list_collection_names()
    assert "customers" in collections
