from pytest_mock_resources import mongo_fixture

mongo = mongo_fixture()


def test_query(mongo):
    collection = mongo["customers"]
    to_insert = [
        {"name": "John", "address": "Highway 37"},
        {"name": "Viola", "address": "Highway 37"},
    ]
    collection.insert_many(to_insert)

    query = {"address": "Highway 37"}
    result = collection.find(query).sort("name")
    returned = list(result)
    assert returned == sorted(to_insert, key=lambda x: x["name"])
