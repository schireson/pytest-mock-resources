import asyncio

import pytest

from pytest_mock_resources.fixture.base import run_coroutine


async def double(value):
    await asyncio.sleep(0)
    return value * 2


def test_run_coroutine_returns_the_result():
    assert run_coroutine(double(2)) == 4


def test_run_coroutine_works_inside_a_running_event_loop():
    async def outer():
        return run_coroutine(double(3))

    assert asyncio.run(outer()) == 6


def test_run_coroutine_leaves_the_event_loop_of_the_thread_alone():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        run_coroutine(double(1))
        assert asyncio.get_event_loop() is loop
    finally:
        asyncio.set_event_loop(None)
        loop.close()


def test_run_coroutine_raises_the_exception_of_the_coroutine():
    async def fail():
        raise ValueError("nope")

    with pytest.raises(ValueError, match="nope"):
        run_coroutine(fail())
