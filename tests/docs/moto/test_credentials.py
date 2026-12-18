import boto3

from pytest_mock_resources import moto_fixture

moto = moto_fixture()


def test_create_custom_client(moto):
    # A client created outside of the fixture needs the same credentials, to talk to the same
    # (fake) AWS account.
    kwargs = moto.pmr_credentials.as_kwargs()
    s3 = boto3.client("s3", **kwargs)
    s3.create_bucket(Bucket="foo")

    assert [b["Name"] for b in moto.client("s3").list_buckets()["Buckets"]] == ["foo"]
