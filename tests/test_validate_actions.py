import pytest

from pytest_mock_resources.action import AbstractAction, validate_actions


class OnlyForMoto(AbstractAction):
    fixtures = ("moto",)

    def apply(self, conn):
        pass


def test_an_action_for_the_fixture_is_accepted():
    validate_actions([OnlyForMoto()], fixture="moto")


def test_an_action_for_another_fixture_is_rejected():
    with pytest.raises(ValueError, match="postgres_fixture"):
        validate_actions([OnlyForMoto()], fixture="postgres")
