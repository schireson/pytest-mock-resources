from sqlalchemy import create_engine, text


def verify_relational(connection, credentials, session=False):
    """Verify connection to the same database as the one given to the test function, using credentials."""
    assert credentials

    create_table = text("create table foo (id integer)")
    if not session:
        with connection.begin() as conn:
            conn.execute(create_table)
    else:
        connection.execute(create_table)
        connection.execute(text("commit"))

    manual_engine = create_engine(credentials.as_url())
    try:
        with manual_engine.connect() as conn:
            conn.execute(text("select * from foo"))
    finally:
        manual_engine.dispose()
