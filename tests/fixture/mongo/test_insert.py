from pytest_mock_resources import mongo_fixture

mongo = mongo_fixture()


def test_insert_one(mongo):
    collection = mongo["customers"]
    to_insert = {"name": "John", "address": "Highway 37"}
    collection.insert_one(to_insert)
    returned = collection.find_one()
    assert returned == to_insert


def test_insert_all(mongo):
    collection = mongo["customers"]
    to_insert = [
        {"name": "Amy", "address": "Apple st 652"},
        {"name": "Hannah", "address": "Mountain 21"},
        {"name": "Michael", "address": "Valley 345"},
        {"name": "Sandy", "address": "Ocean blvd 2"},
        {"name": "Betty", "address": "Green Grass 1"},
        {"name": "Richard", "address": "Sky st 331"},
        {"name": "Susan", "address": "One way 98"},
        {"name": "Vicky", "address": "Yellow Garden 2"},
        {"name": "Ben", "address": "Park Lane 38"},
        {"name": "William", "address": "Central st 954"},
        {"name": "Chuck", "address": "Main Road 989"},
        {"name": "Viola", "address": "Sideway 1633"},
    ]
    collection.insert_many(to_insert)
    result = collection.find().sort("name")
    returned = list(result)
    assert returned == sorted(to_insert, key=lambda x: x["name"])
