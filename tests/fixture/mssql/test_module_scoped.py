def test_module_scoped_mssql_fixture_gives_each_test_in_the_module_the_same_database(
    pytester, pmr_mssql_container
):
    pytester.makepyfile(
        """
        from pytest_mock_resources import mssql_fixture

        mssql = mssql_fixture(scope="module")
        database_names = []


        def test_first(mssql):
            database_names.append(mssql.url.database)


        def test_second(mssql):
            assert database_names == [mssql.url.database]
        """
    )

    result = pytester.runpytest_subprocess()

    result.assert_outcomes(passed=2)
