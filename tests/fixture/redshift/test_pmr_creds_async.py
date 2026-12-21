import pytest

from pytest_mock_resources import redshift_fixture

redshift = redshift_fixture(async_=True)
redshift_session = redshift_fixture(async_=True, session=True)


@pytest.mark.asyncio
async def test_redshift_async_pmr_credentials(redshift):
    assert redshift.sync_engine.pmr_credentials


@pytest.mark.asyncio
async def test_redshift_async_session_pmr_credentials(redshift_session):
    assert (await redshift_session.connection()).sync_engine.pmr_credentials
