import asyncio
import dataclasses
import uuid
import warnings
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable, Coroutine, Optional, TypeVar, Union

import pytest
from typing_extensions import Literal

from pytest_mock_resources.config import DockerContainerConfig

C = TypeVar("C", bound=DockerContainerConfig)
T = TypeVar("T")


class DatabaseDropWarning(UserWarning):
    """Warn when a per-test database could not be dropped at fixture teardown."""


def warn_drop_failed(database_name, error):
    warnings.warn(
        f"Failed to drop database {database_name!r} at fixture teardown: {error}",
        DatabaseDropWarning,
        stacklevel=2,
    )


def generate_fixture_id(enabled: bool = True, name=""):
    if enabled:
        uuid_str = str(uuid.uuid4()).replace("-", "_")
        return "_".join(["pmr_template", name, uuid_str])
    return None


def asyncio_fixture(async_fixture, scope="function"):
    # pytest-asyncio in versions >=0.17 force you to use a `pytest_asyncio.fixture`
    # call instead of `pytest.fixture`. Given that this would introduce an unnecessary
    # dependency on pytest-asyncio (when there are other alternatives) seems less than
    # ideal, so instead we can just set the flag that they set, as the indicator.
    async_fixture._force_asyncio_fixture = True

    fixture = pytest.fixture(scope=scope)
    return fixture(async_fixture)


def run_coroutine(coroutine: Coroutine[Any, Any, T]) -> T:
    """Run a coroutine to completion in a thread (and event loop) of its own.

    This works regardless of whether an event loop is already running in the calling thread, and
    leaves the calling thread's event loop alone.
    """
    with ThreadPoolExecutor(max_workers=1) as executor:
        return executor.submit(asyncio.run, coroutine).result()


Scope = Union[
    Literal["session"],
    Literal["package"],
    Literal["module"],
    Literal["class"],
    Literal["function"],
]


def config_fixture(
    config_cls: Callable[..., C],
    config: Optional[C] = None,
    *,
    scope: Scope = "session",
    **config_kwargs: Any,
):
    """Produce a fixture which resolves a statically constructed `config_cls` instance.

    When a base `config` is given, the `config_kwargs` are applied on top of it.
    The config is constructed eagerly, so invalid arguments fail at definition time.
    """
    if config is None:
        config = config_cls(**config_kwargs)
    elif config_kwargs:
        config = dataclasses.replace(config, **config_kwargs)

    @pytest.fixture(scope=scope)
    def fixture() -> C:
        return config.resolve()

    return fixture
