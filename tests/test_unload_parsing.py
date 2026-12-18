import pytest

from pytest_mock_resources.fixture.redshift.patch.mock_s3_unload import _parse_s3_command

pytestmark = pytest.mark.redshift

TAIL = " TO 's3://bucket/key' AUTHORIZATION 'aws_access_key_id=AAAA;aws_secret_access_key=BBBB'"


@pytest.mark.parametrize(
    "query,expected",
    [
        ("(select * from t)", "select * from t"),
        ("('select * from t')", "select * from t"),
        ("('select * from t where a = ''x''')", "select * from t where a = 'x'"),
        # The `to` and parentheses of string literals are not the end of the query.
        ("('select ''go to market'' as x')", "select 'go to market' as x"),
        ("(select 'go to (market' as x from t)", "select 'go to (market' as x from t"),
        ("(select count(*) from t where (a = 1))", "select count(*) from t where (a = 1)"),
        ("(\nselect 1\n)", "select 1"),
    ],
)
def test_unload_select_statement(query, expected):
    params = _parse_s3_command(f"UNLOAD {query}{TAIL}")

    assert params["select_statement"].strip() == expected
    assert params["s3_uri"] == "s3://bucket/key"
    assert params["aws_access_key_id"] == "AAAA"


def test_unload_options_follow_a_quoted_query():
    params = _parse_s3_command(f"unload ('select 1'){TAIL} GZIP DELIMITER AS ','")

    assert params["gzip"] is True
    assert params["delimiter"] == ","


@pytest.mark.parametrize(
    "statement",
    [
        "UNLOAD",
        "UNLOAD select 1 TO 's3://b/k'",
        "UNLOAD ('select 1' TO 's3://b/k'",
        "UNLOAD ('select 1) TO 's3://b/k'",
        "UNLOAD ('select 1')",
    ],
)
def test_unload_malformed_statements_raise_value_error(statement):
    with pytest.raises(ValueError):
        _parse_s3_command(statement)
