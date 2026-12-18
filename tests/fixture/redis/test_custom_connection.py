from redis import from_url, Redis

from pytest_mock_resources import redis_fixture

redis = redis_fixture()


def test_custom_connection(redis):
    r = Redis(**redis.pmr_credentials.as_redis_kwargs())
    r.set("foo", "bar")
    value = r.get("foo").decode("utf-8")
    assert value == "bar"


def test_custom_connection_url(redis):
    r = from_url(redis.pmr_credentials.as_url())
    r.set("foo", "bar")
    value = r.get("foo").decode("utf-8")
    assert value == "bar"
