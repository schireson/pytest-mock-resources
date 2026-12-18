from pytest_mock_resources import mongo_fixture

mongo = mongo_fixture()


def test_create_custom_connection(mongo):
    from pymongo import MongoClient

    client = MongoClient(**mongo.pmr_credentials.as_mongo_kwargs())
    db = client[mongo.pmr_credentials.database]

    collection = db["customers"]
    to_insert = [
        {"name": "John", "address": "Highway 37"},
        {"name": "Viola", "address": "Highway 37"},
    ]
    collection.insert_many(to_insert)

    result = collection.find().sort("name")
    returned = list(result)

    assert returned == to_insert
