from pytest_mock_resources import redis_fixture

redis = redis_fixture()


def _list_setup(redis):
    redis.lpush("dbs", "mongo")
    redis.lpush("dbs", "redis")
    redis.lpush("dbs", "postgres")
    redis.lpush("dbs", "mysql")
    redis.lpush("dbs", "mysql_lite")


def test_lset(redis):
    _list_setup(redis)
    items = redis.lrange("dbs", 0, 4)
    assert items == [b"mysql_lite", b"mysql", b"postgres", b"redis", b"mongo"]


def test_list_operations(redis):
    _list_setup(redis)
    assert redis.llen("dbs") == 5
    assert redis.lindex("dbs", 1) == b"mysql"
    assert redis.lpop("dbs") == b"mysql_lite"

    redis.rpush("dbs", "RabbitMQ")
    assert redis.rpop("dbs") == b"RabbitMQ"

    redis.ltrim("dbs", 1, -1)
    rest = redis.lrange("dbs", 0, -1)
    assert rest == [b"postgres", b"redis", b"mongo"]
