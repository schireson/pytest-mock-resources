import pytest

pytest_plugins = ["pytester"]

FACTORY = """
import pytest

from pytest_mock_resources.companions import companion_value, with_companions


def thing_fixture(scope="function"):
    @pytest.fixture(scope=scope)
    def credentials():
        return object()

    @pytest.fixture(scope=scope)
    def client(*_, request):
        return (
            companion_value(request, "credentials", lambda: "fallback"),
            request.getfixturevalue("pmr_marker"),
        )

    return with_companions(client, credentials=credentials)


@pytest.fixture
def pmr_marker():
    return "marker"
"""


@pytest.fixture
def factory(pytester):
    pytester.makepyfile(factory=FACTORY)


def test_a_module_level_fixture_gets_its_companion(pytester, factory):
    pytester.makepyfile(
        """
        from factory import thing_fixture, pmr_marker

        thing = thing_fixture()

        def test_it(thing, thing_credentials):
            credentials, marker = thing
            assert credentials is thing_credentials
            assert marker == "marker"
        """
    )

    pytester.runpytest().assert_outcomes(passed=1)


def test_each_fixture_gets_its_own_companion(pytester, factory):
    pytester.makepyfile(
        """
        from factory import thing_fixture, pmr_marker

        first = thing_fixture()
        second = thing_fixture()

        def test_it(first, second, first_credentials, second_credentials):
            assert first[0] is first_credentials
            assert second[0] is second_credentials
            assert first_credentials is not second_credentials
        """
    )

    pytester.runpytest().assert_outcomes(passed=1)


def test_a_conftest_fixture_gets_its_companion(pytester, factory):
    pytester.makeconftest(
        """
        from factory import thing_fixture, pmr_marker

        thing = thing_fixture()
        """
    )
    pytester.makepyfile(
        """
        def test_it(thing, thing_credentials):
            assert thing[0] is thing_credentials
        """
    )

    pytester.runpytest().assert_outcomes(passed=1)


def test_an_existing_fixture_with_the_name_of_the_companion_is_left_alone(pytester, factory):
    pytester.makepyfile(
        """
        import pytest
        from factory import thing_fixture, pmr_marker

        thing = thing_fixture()

        @pytest.fixture
        def thing_credentials():
            return {"api_key": "not-a-database"}

        def test_it(thing, thing_credentials):
            credentials, marker = thing
            assert thing_credentials == {"api_key": "not-a-database"}
            assert credentials is not thing_credentials
            assert type(credentials) is object
        """
    )

    pytester.runpytest().assert_outcomes(passed=1)


def test_an_existing_fixture_with_the_name_of_the_companion_is_not_evaluated(pytester, factory):
    pytester.makepyfile(
        """
        import pytest
        from factory import thing_fixture, pmr_marker

        thing = thing_fixture()

        @pytest.fixture
        def thing_credentials():
            raise RuntimeError("unrelated fixture was evaluated")

        def test_it(thing):
            pass
        """
    )

    pytester.runpytest().assert_outcomes(passed=1)


def test_a_fixture_without_a_registered_companion_falls_back(pytester, factory):
    pytester.makepyfile(
        """
        from factory import thing_fixture, pmr_marker

        class TestThings:
            thing = thing_fixture()

            def test_it(self, thing):
                assert thing[0] == "fallback"
        """
    )

    pytester.runpytest().assert_outcomes(passed=1)


def test_a_missing_dependency_of_the_companion_is_not_hidden_by_the_fallback(pytester):
    pytester.makepyfile(
        """
        import pytest
        from pytest_mock_resources.companions import companion_value, with_companions

        @pytest.fixture
        def credentials(not_a_fixture):
            return 1

        @pytest.fixture
        def client(*_, request):
            return companion_value(request, "credentials", lambda: "fallback")

        thing = with_companions(client, credentials=credentials)

        def test_it(thing):
            pass
        """
    )

    result = pytester.runpytest()
    result.assert_outcomes(errors=1)
    result.stdout.fnmatch_lines(["*fixture 'not_a_fixture' not found*"])


def test_a_module_which_fails_to_import_is_still_reported(pytester):
    pytester.makepyfile(raise_on_import="raise RuntimeError('boom')")
    pytester.makepyfile(test_it="import raise_on_import")

    result = pytester.runpytest()
    result.assert_outcomes(errors=1)
    result.stdout.fnmatch_lines(["*RuntimeError: boom*"])


def test_a_module_level_skip_is_still_reported(pytester):
    pytester.makepyfile(
        test_it="""
        import pytest
        pytest.skip("nope", allow_module_level=True)
        """
    )

    pytester.runpytest().assert_outcomes(skipped=1)
