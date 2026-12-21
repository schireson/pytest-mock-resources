from pytest_mock_resources import mongo_fixture

mongo_1 = mongo_fixture()
mongo_2 = mongo_fixture()


def test_each_mongo_fixture_has_its_own_credentials(
    mongo_1, mongo_2, mongo_1_credentials, mongo_2_credentials
):
    assert mongo_1_credentials.database == mongo_1.name
    assert mongo_2_credentials.database == mongo_2.name
    assert mongo_1_credentials.database != mongo_2_credentials.database
