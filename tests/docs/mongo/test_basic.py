from pytest_mock_resources import mongo_fixture


def insert_into_customer(database):
    collection = database["customer"]
    collection.insert_one({"name": "John", "address": "Highway 37"})


mongo = mongo_fixture()


def test_insert_into_customer(mongo):
    insert_into_customer(mongo)

    returned = mongo["customer"].find_one({}, {"_id": 0})

    assert returned == {"name": "John", "address": "Highway 37"}
