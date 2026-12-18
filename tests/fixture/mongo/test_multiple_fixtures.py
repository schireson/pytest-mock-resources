from pytest_mock_resources import mongo_fixture

mongo_1 = mongo_fixture()
mongo_2 = mongo_fixture()
mongo_3 = mongo_fixture()


def test_multiple_mongos(mongo_1, mongo_2, mongo_3):
    def validate_isolation(db_client):
        collection = db_client["customers"]
        to_insert = [
            {"name": "John", "address": "Highway 37"},
            {"name": "Viola", "address": "Highway 37"},
        ]
        collection.insert_many(to_insert)

        result = collection.find().sort("name")
        returned = list(result)

        assert returned == to_insert

    validate_isolation(mongo_1)
    validate_isolation(mongo_2)
    validate_isolation(mongo_3)
