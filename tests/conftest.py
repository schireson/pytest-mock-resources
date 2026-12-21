import asyncio

import pytest

pytest_plugins = "pytester"


# See https://github.com/spulec/moto/issues/3292#issuecomment-770682026
@pytest.fixture(autouse=True)
def set_aws_region(monkeypatch):
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_teardown(item):
    """Close the event loop which pytest-asyncio installs, but never closes, after a test.

    Otherwise, the loop is closed by the garbage collector whenever it is next replaced (e.g. by
    `asyncio.run`), which fails whichever unrelated test happens to be running at the time.

    Loops shared across tests (i.e. a wider-than-function `event_loop` scope) are left open.
    """
    yield

    # Non-function scoped loops are registered as e.g. `path/to/test.py::<event_loop>`.
    for name, fixturedefs in item._fixtureinfo.name2fixturedefs.items():
        if name.endswith("event_loop") or name.endswith("<event_loop>"):
            if fixturedefs[-1].scope != "function":
                return

    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        return

    if not loop.is_running() and not loop.is_closed():
        loop.close()
