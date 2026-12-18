from sqlalchemy import text

from pytest_mock_resources import postgres_fixture


def sum_of_squares(engine, numbers):
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE number (n INTEGER)"))
        for n in numbers:
            conn.execute(text("INSERT INTO number VALUES (:n)"), {"n": n})

        return conn.execute(text("SELECT SUM(n * n) FROM number")).scalar()


postgres = postgres_fixture()


def test_sum_of_squares(postgres):
    assert sum_of_squares(postgres, [1, 2, 3]) == 14
