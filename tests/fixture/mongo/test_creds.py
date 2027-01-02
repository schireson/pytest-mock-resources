from pytest_mock_resources.fixture.mongo.config import MongoCredentials


def test_as_url():
    credentials = MongoCredentials("localhost", 27017, "db", "db", "pass:word")
    assert credentials.as_url() == "mongodb://db:pass%3Aword@localhost:27017/db"
