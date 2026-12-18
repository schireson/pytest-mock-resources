from pytest_mock_resources import moto_fixture

moto = moto_fixture()


def test_moto_pmr_credentials(moto):
    assert moto
    assert moto.pmr_credentials.aws_access_key_id
    assert moto.pmr_credentials.aws_secret_access_key
