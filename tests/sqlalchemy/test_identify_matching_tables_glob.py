from sqlalchemy import MetaData, Table

from pytest_mock_resources.sqlalchemy import identify_matching_tables


class Test__identify_matching_tables:
    @staticmethod
    def by_tablename(table):
        return table.schema + table.name

    def setup_metadata(self):
        self.metadata = metadata = MetaData()

        self.one_foo = Table("foo", metadata, schema="one")
        self.one_foo_bar = Table("foo_bar", metadata, schema="one")
        self.two_foo = Table("foo", metadata, schema="two")
        self.two_far = Table("far", metadata, schema="two")

    def test_no_glob(self):
        self.setup_metadata()
        result = identify_matching_tables(self.metadata, "one.foo")
        assert sorted(result, key=self.by_tablename) == [self.one_foo]

    def test_glob_table_on_schema(self):
        self.setup_metadata()
        result = identify_matching_tables(self.metadata, "one.*")
        assert sorted(result, key=self.by_tablename) == [self.one_foo, self.one_foo_bar]

    def test_glob_schema_on_table(self):
        self.setup_metadata()
        result = identify_matching_tables(self.metadata, "*.foo")
        assert sorted(result, key=self.by_tablename) == [self.one_foo, self.two_foo]

    def test_glob_optional_char(self):
        self.setup_metadata()
        result = identify_matching_tables(self.metadata, "two.f??")
        assert sorted(result, key=self.by_tablename) == [self.two_far, self.two_foo]
