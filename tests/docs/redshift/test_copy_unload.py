import boto3
import moto
from sqlalchemy import text

from pytest_mock_resources import redshift_fixture

CREDENTIALS = (
    "aws_access_key_id=AAAAAAAAAAAAAAAAAAAA;"
    "aws_secret_access_key=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
)


def load_events(engine):
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE events (id INT, kind VARCHAR(16))"))
        conn.execute(
            text(f"COPY events FROM 's3://bucket/events.csv' CREDENTIALS '{CREDENTIALS}' CSV")
        )


def export_events(engine):
    with engine.begin() as conn:
        conn.execute(
            text(
                f"UNLOAD ('SELECT * FROM events ORDER BY id') TO 's3://bucket/export.csv' "
                f"AUTHORIZATION '{CREDENTIALS}' DELIMITER ','"
            )
        )


redshift = redshift_fixture()


def test_copy_and_unload(redshift):
    # Any S3 client created within `mock_s3` talks to moto rather than AWS.
    with moto.mock_s3():
        s3 = boto3.client("s3", region_name="us-east-1")
        s3.create_bucket(Bucket="bucket")
        # The (mock) COPY expects the file to start with a header row.
        s3.put_object(Bucket="bucket", Key="events.csv", Body=b"id,kind\n1,a\n2,b\n")

        load_events(redshift)

        with redshift.connect() as conn:
            assert conn.execute(text("SELECT COUNT(*) FROM events")).scalar() == 2

        export_events(redshift)

        body = s3.get_object(Bucket="bucket", Key="export.csv")["Body"].read().decode()
        assert body.splitlines() == ["id,kind", "1,a", "2,b"]
