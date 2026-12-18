from pytest_mock_resources import moto_fixture, S3Bucket, S3Object

bucket = S3Bucket("test")

moto = moto_fixture(
    S3Bucket("other-bucket"),
    bucket,
    bucket.object("test.csv", "a,b,c\n1,2,3"),
    S3Object("other-bucket", "empty.txt", ""),
)


def test_bucket_and_objects_exist(moto):
    resource = moto.resource("s3")

    objects = list(resource.Bucket("test").objects.all())

    assert [obj.key for obj in objects] == ["test.csv"]
    assert objects[0].get()["Body"].read() == b"a,b,c\n1,2,3"
    assert [obj.key for obj in resource.Bucket("other-bucket").objects.all()] == ["empty.txt"]
