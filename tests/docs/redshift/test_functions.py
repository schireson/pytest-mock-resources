from sqlalchemy import text

from pytest_mock_resources import redshift_fixture

redshift = redshift_fixture()


def test_redshift_functions(redshift):
    with redshift.connect() as conn:
        median = conn.execute(
            text("SELECT MEDIAN(n) FROM (SELECT 1 AS n UNION SELECT 2 UNION SELECT 9) t")
        ).scalar()
        names = conn.execute(
            text("SELECT LISTAGG(n, ',') FROM (SELECT 'a' AS n UNION ALL SELECT 'b') t")
        ).scalar()
        # Redshift's `DATEADD(<datepart>, <interval>, <date>)`.
        tomorrow = conn.execute(text("SELECT DATEADD('day', 1, '2018-01-01'::date)")).scalar()

    assert median == 2
    assert names == "a,b"
    assert str(tomorrow) == "2018-01-02 00:00:00"
