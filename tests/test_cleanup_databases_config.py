import pytest

from pytest_mock_resources.hooks import use_cleanup_container, use_cleanup_databases


def test_cleanup_databases_defaults_to_enabled(pytester):
    config = pytester.parseconfig()

    assert use_cleanup_databases(config) is True


@pytest.mark.parametrize(
    "args,expected",
    [
        (["--pmr-cleanup-databases"], True),
        (["--no-pmr-cleanup-databases"], False),
    ],
)
def test_cleanup_databases_follows_command_line_flag(pytester, args, expected):
    config = pytester.parseconfig(*args)

    assert use_cleanup_databases(config) is expected


@pytest.mark.parametrize("ini_value,expected", [("true", True), ("false", False)])
def test_cleanup_databases_follows_ini_setting(pytester, ini_value, expected):
    pytester.makeini(f"[pytest]\npmr_cleanup_databases = {ini_value}\n")

    config = pytester.parseconfig()

    assert use_cleanup_databases(config) is expected


@pytest.mark.parametrize(
    "ini_value,arg,expected",
    [
        ("false", "--pmr-cleanup-databases", True),
        ("true", "--no-pmr-cleanup-databases", False),
    ],
)
def test_cleanup_databases_command_line_flag_overrides_ini_setting(
    pytester, ini_value, arg, expected
):
    pytester.makeini(f"[pytest]\npmr_cleanup_databases = {ini_value}\n")

    config = pytester.parseconfig(arg)

    assert use_cleanup_databases(config) is expected


@pytest.mark.parametrize(
    "arg,override",
    [
        ("--no-pmr-cleanup-databases", True),
        ("--pmr-cleanup-databases", False),
    ],
)
def test_cleanup_databases_fixture_argument_overrides_command_line_flag(pytester, arg, override):
    config = pytester.parseconfig(arg)

    assert use_cleanup_databases(config, override=override) is override


@pytest.mark.parametrize(
    "ini_value,args,expected",
    [
        (None, [], True),
        ("false", [], False),
        ("false", ["--pmr-cleanup-container"], True),
        ("true", ["--no-pmr-cleanup-container"], False),
        (None, ["--no-pmr-cleanup-container"], False),
    ],
)
def test_cleanup_container_resolution(pytester, ini_value, args, expected):
    if ini_value is not None:
        pytester.makeini(f"[pytest]\npmr_cleanup_container = {ini_value}\n")

    config = pytester.parseconfig(*args)

    assert use_cleanup_container(config) is expected


@pytest.mark.parametrize(
    "ini_value,args,kills",
    [
        (None, [], True),
        ("false", [], False),
        (None, ["--no-pmr-cleanup-container"], False),
        ("false", ["--pmr-cleanup-container"], True),
    ],
)
def test_the_main_process_of_multiprocess_safe_mode_honors_cleanup_container(
    pytester, monkeypatch, ini_value, args, kills
):
    from types import SimpleNamespace

    from pytest_mock_resources import hooks

    if ini_value is not None:
        pytester.makeini(f"[pytest]\npmr_cleanup_container = {ini_value}\n")

    config = pytester.parseconfig("--pmr-multiprocess-safe", *args)

    requested = []

    def get_docker_client(config):
        requested.append(config)
        # Stands in for the docker extra being unavailable, which ends the hook early.
        raise ImportError

    monkeypatch.setattr(hooks, "get_docker_client", get_docker_client)

    hooks.pytest_sessionfinish(SimpleNamespace(config=config), exitstatus=0)

    assert bool(requested) is kills
