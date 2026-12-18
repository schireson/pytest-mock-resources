import re
from pathlib import Path

from pytest_mock_resources import hooks

REFERENCE = Path(__file__).parent.parent / "docs" / "source" / "configuration" / "reference.rst"


class Parser:
    def __init__(self):
        self.options = []
        self.inis = []

    def getgroup(self, name):
        return self

    def addoption(self, *names, **kwargs):
        self.options.extend(names)

    def addini(self, name, *args, **kwargs):
        self.inis.append(name)


def test_the_settings_reference_lists_every_registered_option():
    parser = Parser()
    hooks.pytest_addoption(parser)
    reference = REFERENCE.read_text()

    documented = set(re.findall(r"``(--?[\w-]+|pmr_\w+)``", reference))

    assert set(parser.options) <= documented
    assert set(parser.inis) <= documented
