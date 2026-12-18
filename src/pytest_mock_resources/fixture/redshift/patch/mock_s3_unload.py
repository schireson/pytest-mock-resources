import csv
import gzip
import io

from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.fixture.redshift.patch.mock_s3_copy import strip


def mock_s3_unload_command(statement, cursor):
    params = _parse_s3_command(statement)

    return _mock_s3_unload(
        select_statement=params["select_statement"],
        s3_uri=params["s3_uri"],
        aws_secret_access_key=params["aws_secret_access_key"],
        aws_access_key_id=params["aws_access_key_id"],
        cursor=cursor,
        delimiter=params.get("delimiter", "|"),
        is_gzipped=params["gzip"],
    )


_SYNTAX = (
    "Redshift fixture only supports S3 Unload statements with the following syntax: "
    "UNLOAD ('select-statement') TO 's3://object-path/name-prefix'"
    "authorization 'aws_access_key_id=<aws_access_key_id>;"
    "aws_secret_access_key=<aws_secret_access_key>'"
    "[GZIP] [DELIMITER [ AS ] 'delimiter-char']"
)


def _split_query(statement):
    """Split `UNLOAD (<query>) <rest>` into the query and the rest.

    The query may be a quoted string (in which case it is unquoted) or bare SQL. The tokenizer is
    used, rather than splitting on whitespace, so that a `to` (or a parenthesis) within a string
    literal of the query is not mistaken for the end of the query.
    """
    with require_extra(sqlglot="redshift"):
        import sqlglot
        from sqlglot.errors import TokenError
        from sqlglot.tokens import TokenType

    parts = statement.strip().rstrip(";").split(None, 1)
    body = parts[1] if len(parts) > 1 else ""
    try:
        tokens = sqlglot.tokenize(body, read="redshift")
    except TokenError as e:
        raise ValueError(f"Possibly malformed SELECT Statement. Statement = {statement}") from e

    if not tokens or tokens[0].token_type != TokenType.L_PAREN:
        raise ValueError(f"Possibly malformed SELECT Statement. Statement = {statement}. {_SYNTAX}")

    depth = 0
    for index, token in enumerate(tokens):
        if token.token_type == TokenType.L_PAREN:
            depth += 1
        elif token.token_type == TokenType.R_PAREN:
            depth -= 1
            if depth == 0:
                break
    else:
        raise ValueError(f"Possibly malformed SELECT Statement. Statement = {statement}. {_SYNTAX}")

    inner = tokens[1:index]
    if len(inner) == 1 and inner[0].token_type == TokenType.STRING:
        query = inner[0].text
    elif inner:
        query = body[inner[0].start : inner[-1].end + 1]
    else:
        query = ""

    return query, body[token.end + 1 :]


def _parse_s3_command(statement):
    """Format and Parse 'UNLOAD' command."""
    params = {}

    # Fetching select statement
    params["select_statement"], remainder = _split_query(statement)
    tokens = remainder.split()

    # Fetching s3_uri
    if len(tokens) < 2 or tokens.pop(0).lower() != "to":
        raise ValueError(
            "Possibly malformed S3 URI Format. "
            f"Statement = {statement}"
            "Redshift fixture only supports S3 Unload statements with the following syntax: "
            "UNLOAD ('select-statement') TO 's3://object-path/name-prefix'"
            "authorization 'aws_access_key_id=<aws_access_key_id>;"
            "aws_secret_access_key=<aws_secret_access_key>'"
            "[GZIP] [DELIMITER [ AS ] 'delimiter-char']"
        )
    params["s3_uri"] = strip(tokens.pop(0))

    # Fetching authorization
    for token in tokens:
        if "aws_access_key_id" in token.lower() or "aws_secret_access_key" in token.lower():
            # This is because of the following possibiliteis:
            # ... [with ]authorization[ AS] 'aws_access_key_id=x;aws_secret_access_key=y'
            # OR
            # ... [with ]authorization[ AS] 'aws_secret_access_key=y;aws_access_key_id=x'
            # OR
            # ... [with ]authorization[ AS] 'aws_secret_access_key=y;\naws_access_key_id=x'
            # OR
            # ... [with ]authorization[ AS] 'aws_secret_access_key=y; aws_access_key_id=x'
            # Supportred AWS authorization format:
            # [with ]authorization[ AS] 'aws_secret_access_key=y; aws_access_key_id=x'
            # No Support for additional credential formats, eg IAM roles, etc, yet.
            credentials_list = token.split(";")
            for credentials in credentials_list:
                if "aws_access_key_id" in credentials:
                    params["aws_access_key_id"] = credentials.split("=")[-1]
                elif "aws_secret_access_key" in credentials:
                    params["aws_secret_access_key"] = credentials.split("=")[-1]
                else:
                    raise ValueError(
                        "Possibly malformed AWS Credentials Format. "
                        f"Statement = {statement}"
                        "Redshift fixture only supports S3 Copy statements with the following "
                        "syntax: COPY <table_name> FROM [(column 1, [column2, [..]])] '"
                        "<file path on S3 bucket>' "
                        "credentials 'aws_access_key_id=<aws_access_key_id>;"
                        "aws_secret_access_key=<aws_secret_access_key>' "
                        "Supportred AWS credentials format: "
                        "[with ]credentials[ AS] 'aws_secret_access_key=y; aws_access_key_id=x'"
                        " No Support for additional credential formats, eg IAM roles, etc, yet."
                    )

    # Fetching GZIP Flag
    params["gzip"] = False
    for token in tokens:
        if strip(token.lower()) == "gzip":
            params["gzip"] = True

    # Fetching delimiter
    for index, token in enumerate(tokens):
        if token.lower() == "delimiter":
            try:
                if tokens[index + 1].lower() != "as":
                    params["delimiter"] = strip(tokens[index + 1])
                else:
                    params["delimiter"] = strip(tokens[index + 2])
            except IndexError:
                raise ValueError(
                    "Possibly malformed Delimiter Format. "
                    f"Statement = {statement}"
                    "Redshift fixture only supports S3 Unload statements with the following"
                    "syntax: UNLOAD ('select-statement') TO 's3://object-path/name-prefix'"
                    "authorization 'aws_access_key_id=<aws_access_key_id>;"
                    "aws_secret_access_key=<aws_secret_access_key>'"
                    "[GZIP] [DELIMITER [ AS ] 'delimiter-char']"
                )
    return params


def _mock_s3_unload(
    select_statement,
    s3_uri,
    aws_secret_access_key,
    aws_access_key_id,
    cursor,
    delimiter,
    is_gzipped,
):
    """Execute patched 'unload' command."""
    # Parsing s3 uri
    ending_index = len(s3_uri)
    path_to_file = s3_uri[5:ending_index]
    bucket, key = path_to_file.split("/", 1)

    cursor.execute(select_statement)
    result = cursor.fetchall()
    column_names = [desc[0] for desc in cursor.description]
    buffer = get_data_csv(
        result, column_names=column_names, is_gzipped=is_gzipped, delimiter=delimiter
    )

    # Push the data to the S3 Bucket.
    with require_extra(boto3="redshift"):
        import boto3

    conn = boto3.resource(
        "s3", aws_access_key_id=aws_access_key_id, aws_secret_access_key=aws_secret_access_key
    )
    conn.create_bucket(Bucket=bucket)
    obj = conn.Object(bucket, key)
    obj.put(Body=buffer)


def get_data_csv(rows, column_names, is_gzipped=False, delimiter="|", **additional_to_csv_options):
    result = io.BytesIO()
    buffer = result
    if is_gzipped:
        buffer = gzip.GzipFile(fileobj=buffer, mode="wb")

    wrapper = io.TextIOWrapper(buffer)

    writer = csv.DictWriter(
        wrapper,
        fieldnames=column_names,
        delimiter=delimiter,
        quoting=csv.QUOTE_MINIMAL,
        quotechar='"',
        lineterminator="\n",
        skipinitialspace=True,
        doublequote=True,
    )
    writer.writeheader()
    for row in rows:
        writer.writerow(dict(zip(column_names, row)))

    wrapper.detach()

    if is_gzipped:
        buffer.close()

    result.seek(0)
    return result
