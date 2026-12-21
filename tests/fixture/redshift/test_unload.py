import moto
import sqlalchemy
from sqlalchemy.sql import text

from pytest_mock_resources import redshift_fixture
from tests.fixture.redshift.utils import (
    fetch_values_from_s3_and_assert,
    randomcase,
    setup_table_and_insert_data,
    UNLOAD_TEMPLATE,
)

redshift = redshift_fixture()


def test_unload(redshift):
    """Test if a file is created with the appropriate data."""
    with moto.mock_s3():
        setup_table_and_insert_data(redshift)

        with redshift.begin() as conn:
            conn.execute(
                text(
                    UNLOAD_TEMPLATE.format(
                        COMMAND="UNLOAD",
                        SELECT_STATEMENT="select * from test_s3_unload_from_redshift",
                        TO="TO",
                        LOCATION="s3://mybucket/myfile.csv",
                        AUTHORIZATION="AUTHORIZATION",
                        OPTIONAL_ARGS="",
                    )
                )
            )

        fetch_values_from_s3_and_assert(redshift, is_gzipped=False)


def test_unload_case_senesitivity(redshift):
    """Test case sensitivity for UNLOAD command."""
    with moto.mock_s3():
        setup_table_and_insert_data(redshift)

        with redshift.begin() as conn:
            conn.execute(
                text(
                    UNLOAD_TEMPLATE.format(
                        COMMAND=randomcase("UNLOAD"),
                        SELECT_STATEMENT="select * from test_s3_unload_from_redshift",
                        TO=randomcase("TO"),
                        LOCATION="s3://mybucket/myfile.csv",
                        AUTHORIZATION=randomcase("AUTHORIZATION"),
                        OPTIONAL_ARGS="",
                    )
                )
            )

        fetch_values_from_s3_and_assert(redshift, is_gzipped=False)


def test_unload_gzipped(redshift):
    """Test gzip support."""
    with moto.mock_s3():
        setup_table_and_insert_data(redshift)

        with redshift.begin() as conn:
            conn.execute(
                text(
                    UNLOAD_TEMPLATE.format(
                        COMMAND="UNLOAD",
                        SELECT_STATEMENT="select * from test_s3_unload_from_redshift",
                        TO="TO",
                        LOCATION="s3://mybucket/myfile.csv.gz",
                        AUTHORIZATION="AUTHORIZATION",
                        OPTIONAL_ARGS="GZIP",
                    )
                )
            )

        fetch_values_from_s3_and_assert(redshift, file_name="myfile.csv.gz", is_gzipped=True)


def test_inverted_credentials_string(redshift):
    """Test parsing with an inverted credentials string."""
    with moto.mock_s3():
        setup_table_and_insert_data(redshift)

        with redshift.begin() as conn:
            conn.execute(
                text(
                    (
                        "{COMMAND} ({SELECT_STATEMENT}) {TO} '{LOCATION}' "
                        "{AUTHORIZATION} 'aws_secret_access_key=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA;"
                        "aws_access_key_id=AAAAAAAAAAAAAAAAAAAA'"
                        "{OPTIONAL_ARGS};"
                    ).format(
                        COMMAND="UNLOAD",
                        SELECT_STATEMENT="select * from test_s3_unload_from_redshift",
                        TO="TO",
                        LOCATION="s3://mybucket/myfile.csv",
                        AUTHORIZATION="AUTHORIZATION",
                        OPTIONAL_ARGS="",
                    )
                )
            )

        fetch_values_from_s3_and_assert(redshift, is_gzipped=False)


def test_optional_keywords(redshift):
    """Test command with optimal keyword arguments."""
    with moto.mock_s3():
        setup_table_and_insert_data(redshift)

        with redshift.begin() as conn:
            conn.execute(
                text(
                    UNLOAD_TEMPLATE.format(
                        COMMAND="UNLOAD",
                        SELECT_STATEMENT="select * from test_s3_unload_from_redshift",
                        TO="TO",
                        LOCATION="s3://mybucket/myfile.csv",
                        AUTHORIZATION="WITH AUTHORIZATION AS",
                        OPTIONAL_ARGS="DELIMITER AS ','",
                    )
                )
            )

        fetch_values_from_s3_and_assert(redshift, is_gzipped=False, delimiter=",")


def test_random_spacing(redshift):
    """Test command with random spaces."""
    with moto.mock_s3():
        setup_table_and_insert_data(redshift)

        with redshift.begin() as conn:
            conn.execute(
                text(
                    UNLOAD_TEMPLATE.format(
                        COMMAND="  UNLOAD           ",
                        SELECT_STATEMENT="select * from test_s3_unload_from_redshift",
                        TO="   TO          ",
                        LOCATION="s3://mybucket/myfile.csv",
                        AUTHORIZATION="   AUTHORIZATION         ",
                        OPTIONAL_ARGS="   DELIMITER     AS      ','",
                    )
                )
            )

        fetch_values_from_s3_and_assert(redshift, is_gzipped=False, delimiter=",")


def test_ignores_sqlalchmey_text_obj(redshift):
    """Test command ignores SQLAlchemy Text Objects and raises error."""
    with moto.mock_s3():
        setup_table_and_insert_data(redshift)
        try:
            with redshift.begin() as conn:
                conn.execute(
                    text(
                        UNLOAD_TEMPLATE.format(
                            COMMAND=" UNLOAD",
                            SELECT_STATEMENT="select * from test_s3_unload_from_redshift",
                            TO="TO",
                            LOCATION="s3://mybucket/myfile.csv",
                            AUTHORIZATION="AUTHORIZATION",
                            OPTIONAL_ARGS="DELIMITER AS ','",
                        )
                    )
                )

        # The default engine will try to execute an `UNLOAD` command and will fail, raising a
        # ProgrammingError
        except sqlalchemy.exc.ProgrammingError:
            return
