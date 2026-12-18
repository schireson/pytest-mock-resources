from pytest_mock_resources import moto_fixture


def list_keys(s3_client, bucket):
    response = s3_client.list_objects_v2(Bucket=bucket)
    return [obj["Key"] for obj in response.get("Contents", [])]


moto = moto_fixture()


def test_list_keys(moto):
    # `moto` acts like a `boto3.Session`.
    s3 = moto.client("s3")
    s3.create_bucket(Bucket="test")
    s3.put_object(Bucket="test", Key="a.csv", Body=b"a,b\n1,2")

    assert list_keys(s3, "test") == ["a.csv"]
