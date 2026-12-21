import asyncio
import gc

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
    """
    yield

    # Unclosed resources (i.e. a psycopg connection) only warn when garbage collected, and warnings
    # are errors. Collect now, so that a leak fails the test which leaked, rather than whichever
    # unrelated test happens to be running when the collector next runs.
    gc.collect()

    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        return

    if not loop.is_running() and not loop.is_closed():
        loop.close()
