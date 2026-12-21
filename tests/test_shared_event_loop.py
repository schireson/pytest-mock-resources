import asyncio

import pytest

pytestmark = pytest.mark.asyncio(scope="module")


async def test_first():
    await asyncio.sleep(0)


async def test_second_reuses_loop_closed_by_teardown_hook():
    await asyncio.sleep(0)
