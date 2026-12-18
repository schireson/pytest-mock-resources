import pytest

from pytest_mock_resources.fixture.redshift.patch.mock_s3_copy import _split_table_name


def test_a_bare_table_has_no_schema():
    assert _split_table_name("thing") == (None, "thing")


def test_a_qualified_table_is_split():
    assert _split_table_name("other.thing") == ("other", "thing")


def test_more_than_two_parts_is_rejected():
    with pytest.raises(ValueError, match="Cannot determine schema/table name"):
        _split_table_name("db.other.thing")
