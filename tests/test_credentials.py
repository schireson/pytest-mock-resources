import pytest

from pytest_mock_resources.fixture.mongo.fixture import MongoCredentials
from pytest_mock_resources.fixture.redis.fixture import RedisCredentials


@pytest.mark.parametrize(
    "credentials,url",
    [
        (
            RedisCredentials("localhost", 6379, 3, None, None),
            "redis://localhost:6379/3",
        ),
        (
            RedisCredentials("localhost", 6379, 0, "user", "p@ss/word"),
            "redis://user:p%40ss%2Fword@localhost:6379/0",
        ),
        (
            RedisCredentials("localhost", 6379, 0, None, "secret"),
            "redis://:secret@localhost:6379/0",
        ),
        (
            MongoCredentials("localhost", 27017, "db", "db", "pass:word"),
            "mongodb://db:pass%3Aword@localhost:27017/db",
        ),
    ],
)
def test_as_url(credentials, url):
    assert credentials.as_url() == url


def test_credentials_are_dictable():
    credentials = RedisCredentials("localhost", 6379, 1, None, None)
    assert dict(credentials) == {
        "host": "localhost",
        "port": 6379,
        "database": 1,
        "username": None,
        "password": None,
    }
