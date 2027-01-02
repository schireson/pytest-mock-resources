from pytest_mock_resources import mongo_fixture

mongo = mongo_fixture()


def test_delete_one(mongo):
    collection = mongo["customers"]
    to_insert = [
        {"name": "John", "address": "Highway 37"},
        {"name": "Viola", "address": "Highway 37"},
    ]
    collection.insert_many(to_insert)

    query = {"name": {"$regex": "^J"}}
    collection.delete_one(query)
    result = collection.find().sort("name")
    returned = list(result)

    assert returned == sorted(to_insert[1:], key=lambda x: x["name"])


def test_delete_all(mongo):
    collection = mongo["customers"]
    to_insert = [
        {"name": "John", "address": "Highway 37"},
        {"name": "Viola", "address": "Highway 37"},
    ]
    collection.insert_many(to_insert)

    query = {"address": "Highway 37"}
    collection.delete_many(query)

    result = collection.find()
    returned = list(result)

    assert returned == []
