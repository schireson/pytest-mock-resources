from sqlalchemy import text

from pytest_mock_resources import redshift_fixture


def create_events(engine):
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE events (id INT, kind VARCHAR(16)) DISTKEY(id) SORTKEY(id)"))
        conn.execute(text("INSERT INTO events VALUES (1, 'a'), (2, 'b'), (3, 'b')"))


def count_by_kind(engine):
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT kind, COUNT(*) FROM events GROUP BY kind ORDER BY kind"))
        return [tuple(row) for row in rows]


redshift = redshift_fixture()


def test_count_by_kind(redshift):
    create_events(redshift)

    assert count_by_kind(redshift) == [("a", 1), ("b", 2)]
