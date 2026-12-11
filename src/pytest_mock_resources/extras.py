from contextlib import contextmanager


@contextmanager
def require_extra(**extras: str):
    """Re-raise a missing-dependency `ImportError` with an actionable install hint.

    Each keyword maps a top-level module name to the pmr extra which provides it, e.g.
    `require_extra(sqlalchemy="sqlalchemy", pymysql="mysql")`.

    Only an `ImportError` for one of the given modules is translated. Any other `ImportError`
    (e.g. a genuine bug in a transitive import) is propagated untouched.
    """
    try:
        yield
    except ImportError as e:
        missing = (e.name or "").split(".")[0]
        extra = extras.get(missing)
        if extra is None:
            raise

        raise ImportError(
            f"Cannot use this fixture without `{missing}`. "
            f"Install it, e.g. `pip install pytest-mock-resources[{extra}]`."
        ) from e
