from pytest_mock_resources import mongo_fixture

mongo = mongo_fixture()


def test_mongo_pmr_credentials(mongo):
    assert mongo.pmr_credentials
