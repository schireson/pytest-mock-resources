from pytest_mock_resources import Credentials


def test_credentials_can_be_indexed_by_field_name():
    credentials = Credentials(
        drivername="postgresql",
        host="localhost",
        port=5432,
        database="db",
        username="u",
        password="p",
    )

    assert credentials["host"] == "localhost"
    assert credentials["port"] == 5432
