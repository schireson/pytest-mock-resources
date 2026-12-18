from pytest_mock_resources import mssql_fixture

# Any engine keyword argument would do; execution_options can be read back from the engine.
mssql = mssql_fixture(engine_kwargs={"execution_options": {"arbitrary_option": "arbitrary value"}})


def test_mssql_fixture_creates_its_engine_with_engine_kwargs(mssql):
    options = mssql.get_execution_options()

    assert options["arbitrary_option"] == "arbitrary value"
