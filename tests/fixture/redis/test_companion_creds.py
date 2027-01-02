from redis import Redis

from pytest_mock_resources import redis_fixture

redis = redis_fixture()


def test_the_credentials_companion_describes_the_fixture(redis, redis_credentials):
    assert redis_credentials == redis.pmr_credentials

    r = Redis(**redis_credentials.as_redis_kwargs())
    r.set("foo", "bar")
    assert redis.get("foo") == b"bar"
