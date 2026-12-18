import pytest

from pytest_mock_resources.fixture.redshift.patch.sqlalchemy import parse_multiple_statements

pytestmark = pytest.mark.redshift


@pytest.mark.parametrize(
    "sql,expected",
    [
        ("select 1", ["select 1"]),
        ("select 1;", ["select 1"]),
        ("select 1; select 2;", ["select 1", "select 2"]),
        ("select ';' as x; select 2", ["select ';' as x", "select 2"]),
        ("select 1 -- a; b\n; select 2", ["select 1 -- a; b", "select 2"]),
        (
            "create function f() returns int as $$ begin select 1; end $$ language plpgsql; select 3",
            [
                "create function f() returns int as $$ begin select 1; end $$ language plpgsql",
                "select 3",
            ],
        ),
        # Quoted identifiers are left alone.
        ('select "Name" from "T"; select 2', ['select "Name" from "T"', "select 2"]),
        (
            "unload ('select 1; ') to 's3://b/k'; select 2",
            ["unload ('select 1; ') to 's3://b/k'", "select 2"],
        ),
    ],
)
def test_parse_multiple_statements(sql, expected):
    assert parse_multiple_statements(sql) == expected


def test_unterminated_statements_are_left_to_the_database():
    assert parse_multiple_statements("select 'oops; select 2") == ["select 'oops; select 2"]


def test_empty_input_is_returned_as_is():
    assert parse_multiple_statements(";") == [";"]


@pytest.mark.parametrize(
    "sql,expected",
    [
        ("SELECT 1; -- note", ["SELECT 1"]),
        ("SELECT 1; /* note */", ["SELECT 1"]),
        ("SELECT 1; -- note\n; SELECT 2", ["SELECT 1", "SELECT 2"]),
        ("-- only a comment", ["-- only a comment"]),
    ],
)
def test_comment_only_fragments_are_not_statements(sql, expected):
    assert parse_multiple_statements(sql) == expected
