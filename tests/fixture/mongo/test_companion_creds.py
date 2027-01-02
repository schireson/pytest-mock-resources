from pytest_mock_resources import mongo_fixture

mongo = mongo_fixture()


def test_the_credentials_companion_describes_the_database_of_the_fixture(mongo, mongo_credentials):
    assert mongo_credentials.database == mongo.name
    assert mongo_credentials.username == mongo.name


def test_the_credentials_companion_connects_without_the_fixture(mongo, mongo_credentials):
    from pymongo import MongoClient

    mongo["customers"].insert_one({"name": "John"})

    client = MongoClient(**mongo_credentials.as_mongo_kwargs())
    assert client[mongo_credentials.database]["customers"].find_one()["name"] == "John"
