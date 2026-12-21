from pytest_mock_resources.fixture.moto.types import generate_account_id


def test_account_ids_are_12_digits():
    for _ in range(100):
        account_id = generate_account_id()
        assert len(account_id) == 12
        assert account_id.isdigit()


def test_account_ids_generated_at_the_same_instant_are_distinct():
    account_ids = {generate_account_id() for _ in range(1000)}

    assert len(account_ids) == 1000
