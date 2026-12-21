import time

import pytest

from pytest_mock_resources import moto_fixture

moto = moto_fixture()
moto_2 = moto_fixture()


@pytest.fixture(autouse=True)
def frozen_clock(monkeypatch):
    # Fixtures created in the same instant must still be isolated, so pin the time they could derive ids from.
    monkeypatch.setattr(time, "time_ns", lambda: 1_700_000_000_000_000_000)


def test_fixtures_created_together_do_not_share_state(moto, moto_2):
    moto.client("s3").create_bucket(Bucket="foo")

    assert moto_2.client("s3").list_buckets()["Buckets"] == []
