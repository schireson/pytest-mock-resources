from unittest import mock

from sqlalchemy import Column, create_engine, Integer, text

from pytest_mock_resources import create_mssql_fixture, MssqlConfig
from pytest_mock_resources.sqlalchemy.compat import declarative_base, URL


def test_mssql_container_accepts_queries_on_its_root_database(pmr_mssql_container):
    config = pmr_mssql_container
    url = URL(
        "mssql+pymssql",
        username=config.username,
        password=config.password,
        host=config.host,
        port=config.port,
        database=config.root_database,
    )
    engine = create_engine(url)

    with engine.connect() as conn:
        result = conn.execute(text("SELECT DB_NAME()")).scalar()

    engine.dispose()
    assert result == config.root_database


def test_mssql_config_in_ci_uses_sql_servers_standard_port():
    with mock.patch.dict("os.environ", {"CI": "true"}, clear=True):
        config = MssqlConfig().resolve()

        assert config.port == 1433


mssql = create_mssql_fixture()
mssql_2 = create_mssql_fixture()


def test_two_mssql_fixtures_in_one_test_are_connected_to_different_databases(mssql, mssql_2):
    with mssql.connect() as conn:
        database_name = conn.execute(text("SELECT DB_NAME()")).scalar()
    with mssql_2.connect() as conn:
        database_name_2 = conn.execute(text("SELECT DB_NAME()")).scalar()

    assert database_name != database_name_2


SchemaBase = declarative_base()


class Thing(SchemaBase):
    __tablename__ = "thing"
    __table_args__ = {"schema": "stuff"}

    id = Column(Integer, primary_key=True)


mssql_with_schema = create_mssql_fixture(SchemaBase)


def test_mssql_fixture_creates_tables_in_a_non_default_schema(mssql_with_schema):
    with mssql_with_schema.connect() as conn:
        tables = conn.execute(
            text("SELECT TABLE_SCHEMA, TABLE_NAME FROM INFORMATION_SCHEMA.TABLES")
        ).fetchall()

    assert [("stuff", "thing")] == [tuple(table) for table in tables]


TwoTableBase = declarative_base()


class Kept(TwoTableBase):
    __tablename__ = "kept"

    id = Column(Integer, primary_key=True)


class Skipped(TwoTableBase):
    __tablename__ = "skipped"

    id = Column(Integer, primary_key=True)


mssql_with_some_tables = create_mssql_fixture(TwoTableBase, tables=["kept"])


def test_mssql_fixture_with_tables_creates_only_those_tables(mssql_with_some_tables):
    with mssql_with_some_tables.connect() as conn:
        rows = conn.execute(text("SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES")).fetchall()

    assert ["kept"] == [row[0] for row in rows]


# Any engine keyword argument would do; execution_options can be read back from the engine.
mssql_with_engine_kwargs = create_mssql_fixture(
    engine_kwargs={"execution_options": {"arbitrary_option": "arbitrary value"}}
)


def test_mssql_fixture_creates_its_engine_with_engine_kwargs(mssql_with_engine_kwargs):
    options = mssql_with_engine_kwargs.get_execution_options()

    assert options["arbitrary_option"] == "arbitrary value"


def test_module_scoped_mssql_fixture_gives_each_test_in_the_module_the_same_database(
    pytester, pmr_mssql_container
):
    pytester.makepyfile(
        """
        from pytest_mock_resources import create_mssql_fixture

        mssql = create_mssql_fixture(scope="module")
        database_names = []


        def test_first(mssql):
            database_names.append(mssql.url.database)


        def test_second(mssql):
            assert database_names == [mssql.url.database]
        """
    )

    result = pytester.runpytest_subprocess()

    result.assert_outcomes(passed=2)


mssql_with_autocommit = create_mssql_fixture(engine_kwargs={"isolation_level": "AUTOCOMMIT"})


def test_mssql_fixture_accepts_an_autocommit_engine(mssql_with_autocommit):
    with mssql_with_autocommit.connect() as conn:
        result = conn.execute(text("SELECT 1")).scalar()

    assert result == 1
