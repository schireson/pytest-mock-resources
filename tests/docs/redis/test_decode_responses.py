from pytest_mock_resources import redis_fixture

redis = redis_fixture(decode_responses=True)


def test_values_are_str_not_bytes(redis):
    redis.set("foo", "bar")

    assert redis.get("foo") == "bar"
