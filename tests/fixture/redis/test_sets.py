from pytest_mock_resources import redis_fixture

redis = redis_fixture()


def _sets_setup(redis):
    redis.sadd("friends:leto", "ghanima")
    redis.sadd("friends:leto", "duncan")
    redis.sadd("friends:paul", "duncan")
    redis.sadd("friends:paul", "gurney")


def test_sadd(redis):
    _sets_setup(redis)
    friends_leto = redis.smembers("friends:leto")
    friends_paul = redis.smembers("friends:paul")
    assert friends_leto == {b"duncan", b"ghanima"}
    assert friends_paul == {b"gurney", b"duncan"}


def test_set_operations(redis):
    _sets_setup(redis)
    inter = redis.sinter("friends:leto", "friends:paul")
    assert inter == {b"duncan"}

    union = redis.sunion("friends:leto", "friends:paul")
    assert union == {b"ghanima", b"duncan", b"gurney"}

    diff = redis.sdiff("friends:leto", "friends:paul")
    assert diff == {b"ghanima"}

    cardinality_leto = redis.scard("friends:leto")
    assert cardinality_leto == 2

    rand_member = redis.srandmember("friends:leto")
    assert rand_member in redis.smembers("friends:leto")

    redis.smove("friends:leto", "friends:paul", "ghanima")
    assert redis.sismember("friends:paul", "ghanima")
