from redis import Redis

from pytest_mock_resources import redis_fixture

redis = redis_fixture()


def test_create_custom_client(redis, redis_credentials):
    client = Redis(**redis_credentials.as_redis_kwargs())
    client.set("foo", "bar")
    client.append("foo", "baz")

    assert redis.get("foo") == b"barbaz"
