from unittest import mock

from pytest_mock_resources import MssqlConfig


def test_mssql_config_in_ci_uses_sql_servers_standard_port():
    with mock.patch.dict("os.environ", {"CI": "true"}, clear=True):
        config = MssqlConfig().resolve()

        assert config.port == 1433
