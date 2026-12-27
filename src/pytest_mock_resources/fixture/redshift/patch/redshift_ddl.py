"""Rewrite Redshift DDL statements for execution on PostgreSQL.

Amazon Redshift accepts table options (DISTKEY, SORTKEY, DISTSTYLE) that
PostgreSQL rejects, and accepts PRIMARY KEY, UNIQUE, and FOREIGN KEY
constraints as unenforced query-planner hints (enforcing only NOT NULL).
Since the fixture is backed by PostgreSQL, DDL statements must have
Redshift-only table options and unenforced constraints removed before
forwarding to the cursor.
"""

import functools
import re
from typing import ClassVar

from pytest_mock_resources.extras import require_extra

_DISTKEY_RE = re.compile(r"\s*\bDISTKEY\b\s*\(\s*[^)]*\)", re.IGNORECASE)
_DISTSTYLE_RE = re.compile(r"\s*\bDISTSTYLE\b\s+(?:AUTO|EVEN|KEY|ALL)\b", re.IGNORECASE)
_SORTKEY_RE = re.compile(
    r"\s*(?:\b(?:COMPOUND|INTERLEAVED)\s+)?\bSORTKEY\b\s*(?:\bAUTO\b|\(\s*[^)]*\))",
    re.IGNORECASE,
)
_CREATE_TABLE_RE = re.compile(
    r"^create\s+(?:(?:global|local)\s+)?(?:temp(?:orary)?\s+|unlogged\s+)?table\b",
    re.IGNORECASE,
)
_ALTER_TABLE_RE = re.compile(r"^alter\s+table\b", re.IGNORECASE)
_CONSTRAINT_KEYWORD_RE = re.compile(r"\b(?:primary|unique|foreign|references)\b", re.IGNORECASE)
_ALTER_ADD_CONSTRAINT_CMD_RE = re.compile(
    r"^table\s+(?:only\s+)?(?:if\s+exists\s+)?"
    r"(?:(?:\"[^\"]+\"|\w+)\.)?(?:\"[^\"]+\"|\w+)\s+"
    r"add\s+(?:constraint\s+(?:\"[^\"]+\"|\w+)\s+)?"
    r"(?:primary\s+key|unique|foreign\s+key)\b",
    re.IGNORECASE,
)
_MULTI_ALTER_ACTION_RE = re.compile(r",\s*(?:add|drop|alter|rename)\b", re.IGNORECASE)

_NOOP_SQL = "SELECT 1"


def _skip_leading_whitespace_and_comments(sql: str) -> str:
    i = 0
    n = len(sql)
    while i < n:
        if sql[i].isspace():
            i += 1
        elif sql.startswith("--", i):
            newline = sql.find("\n", i + 2)
            if newline == -1:
                return ""
            i = newline + 1
        elif sql.startswith("/*", i):
            end = sql.find("*/", i + 2)
            if end == -1:
                return sql[i:]
            i = end + 2
        else:
            break
    return sql[i:]


def is_create_table(sql: str) -> bool:
    """Return True if the SQL starts with a CREATE TABLE statement."""
    return bool(_CREATE_TABLE_RE.match(_skip_leading_whitespace_and_comments(sql)))


def is_alter_table(sql: str) -> bool:
    """Return True if the SQL starts with an ALTER TABLE statement."""
    return bool(_ALTER_TABLE_RE.match(_skip_leading_whitespace_and_comments(sql)))


def is_redshift_ddl(sql: str) -> bool:
    """Return True if the SQL starts with a CREATE TABLE or ALTER TABLE statement."""
    stripped = _skip_leading_whitespace_and_comments(sql)
    return bool(_CREATE_TABLE_RE.match(stripped) or _ALTER_TABLE_RE.match(stripped))


def strip_redshift_table_options(sql: str) -> str:
    """Remove Redshift-only DISTKEY/SORTKEY/DISTSTYLE clauses from the SQL."""
    for pattern in (_DISTKEY_RE, _DISTSTYLE_RE, _SORTKEY_RE):
        sql = pattern.sub("", sql)
    return sql


def rewrite_redshift_ddl(sql: str) -> str:
    """Rewrite Redshift DDL for PostgreSQL without enforcing PK/FK/UNIQUE constraints.

    Strips Redshift-only table options (DISTKEY, SORTKEY, DISTSTYLE) and removes
    PRIMARY KEY, UNIQUE, and FOREIGN KEY constraints while preserving NOT NULL
    (including implicit NOT NULL on PRIMARY KEY columns). ALTER TABLE statements
    whose only actions add unenforced constraints become a no-op (``SELECT 1``).
    """
    if is_create_table(sql):
        sql = strip_redshift_table_options(sql)
    elif not is_alter_table(sql):
        return sql

    if not _CONSTRAINT_KEYWORD_RE.search(sql):
        return sql

    return _strip_constraints(sql)


@functools.lru_cache(maxsize=1)
def _postgres_dialect():
    """Build a PostgreSQL sqlglot dialect that preserves SERIAL types for PG 9.6+."""
    from sqlglot import exp
    from sqlglot.dialects.postgres import Postgres

    class _RedshiftBackedPostgres(Postgres):
        class Generator(Postgres.Generator):
            TRANSFORMS: ClassVar[dict] = {
                k: v for k, v in Postgres.Generator.TRANSFORMS.items() if k is not exp.ColumnDef
            }

    return _RedshiftBackedPostgres


def _extract_identifier_name(node, exp):
    while isinstance(node, (exp.Ordered, exp.Column)):
        node = node.this
    if isinstance(node, exp.Identifier):
        return node.name if node.quoted else node.name.lower()
    return None


def _ensure_not_null(col_def, exp) -> None:
    constraints = list(col_def.constraints)
    has_not_null = False
    cleaned = []
    for constraint in constraints:
        if isinstance(constraint.kind, exp.NotNullColumnConstraint):
            if constraint.kind.args.get("allow_null"):
                continue
            has_not_null = True
        cleaned.append(constraint)

    if not has_not_null:
        cleaned.append(exp.ColumnConstraint(kind=exp.NotNullColumnConstraint()))

    col_def.set("constraints", cleaned)


def _strip_column_def_constraints(col_def, exp) -> bool:
    constraints = list(col_def.constraints)
    if not constraints:
        return False

    new_constraints = []
    modified = False
    was_pk = False

    for constraint in constraints:
        kind = constraint.kind
        if isinstance(kind, exp.PrimaryKeyColumnConstraint):
            was_pk = True
            modified = True
            continue
        if isinstance(kind, (exp.UniqueColumnConstraint, exp.Reference)):
            modified = True
            continue
        new_constraints.append(constraint)

    if not modified:
        return False

    col_def.set("constraints", new_constraints)
    if was_pk:
        _ensure_not_null(col_def, exp)
    return True


def _collect_pk_columns(pk_expr, exp):
    names = set()
    for expr in pk_expr.expressions:
        name = _extract_identifier_name(expr, exp)
        if name is not None:
            names.add(name)
    return names


def _filter_constraint_node(node, exp):
    if isinstance(node, exp.PrimaryKey):
        return False, True, _collect_pk_columns(node, exp)

    if isinstance(node, (exp.UniqueColumnConstraint, exp.ForeignKey)):
        return False, True, set()

    if isinstance(node, exp.Constraint):
        pk_columns = set()
        remaining = []
        modified = False
        for inner in node.expressions:
            keep_inner, inner_mod, inner_pks = _filter_constraint_node(inner, exp)
            pk_columns.update(inner_pks)
            if inner_mod:
                modified = True
            if keep_inner:
                remaining.append(inner)

        if not modified:
            return True, False, set()
        if not remaining:
            return False, True, pk_columns
        node.set("expressions", remaining)
        return True, True, pk_columns

    return True, False, set()


def _rewrite_create_table(stmt, exp) -> bool:
    if (stmt.args.get("kind") or "").upper() != "TABLE":
        return False

    schema = stmt.this
    if not isinstance(schema, exp.Schema):
        return False

    modified = False
    pk_columns = set()
    new_expressions = []

    for expr in schema.expressions:
        if isinstance(expr, exp.ColumnDef):
            if _strip_column_def_constraints(expr, exp):
                modified = True
            new_expressions.append(expr)
            continue

        keep, expr_modified, expr_pks = _filter_constraint_node(expr, exp)
        pk_columns.update(expr_pks)
        if expr_modified:
            modified = True
        if keep:
            new_expressions.append(expr)

    if not modified:
        return False

    schema.set("expressions", new_expressions)

    if pk_columns:
        for expr in new_expressions:
            if isinstance(expr, exp.ColumnDef):
                col_name = _extract_identifier_name(expr.this, exp)
                if col_name in pk_columns:
                    _ensure_not_null(expr, exp)

    return True


def _rewrite_alter_table(stmt, exp):
    if (stmt.args.get("kind") or "").upper() != "TABLE":
        return True, False

    actions = stmt.args.get("actions") or []
    if not actions:
        return True, False

    modified = False
    pk_columns = set()
    new_actions = []

    for action in actions:
        if isinstance(action, exp.ColumnDef):
            if _strip_column_def_constraints(action, exp):
                modified = True
            new_actions.append(action)
            continue

        if isinstance(action, exp.AddConstraint):
            remaining = []
            action_modified = False
            for expr in action.expressions:
                keep_expr, expr_mod, expr_pks = _filter_constraint_node(expr, exp)
                pk_columns.update(expr_pks)
                if expr_mod:
                    action_modified = True
                if keep_expr:
                    remaining.append(expr)

            if action_modified:
                modified = True
                if remaining:
                    action.set("expressions", remaining)
                    new_actions.append(action)
            else:
                new_actions.append(action)
            continue

        new_actions.append(action)

    if not modified:
        return True, False

    if not new_actions:
        return False, True

    if pk_columns:
        for action in new_actions:
            if isinstance(action, exp.ColumnDef):
                col_name = _extract_identifier_name(action.this, exp)
                if col_name in pk_columns:
                    _ensure_not_null(action, exp)

    stmt.set("actions", new_actions)
    if stmt.args.get("not_valid") and not any(
        isinstance(action, exp.AddConstraint) for action in new_actions
    ):
        stmt.set("not_valid", False)

    return True, True


def _is_noop_alter_command(stmt, exp) -> bool:
    if not isinstance(stmt, exp.Command):
        return False
    if (stmt.this or "").upper() != "ALTER":
        return False
    expr_text = (stmt.text("expression") or "").strip()
    return bool(
        _ALTER_ADD_CONSTRAINT_CMD_RE.match(expr_text)
        and not _MULTI_ALTER_ACTION_RE.search(expr_text)
    )


def _strip_constraints(sql: str) -> str:
    with require_extra(sqlglot="redshift"):
        import sqlglot
        from sqlglot import exp
        from sqlglot.errors import ErrorLevel, SqlglotError

    try:
        statements = sqlglot.parse(sql, read="redshift", error_level=ErrorLevel.RAISE)
    except SqlglotError:
        try:
            statements = sqlglot.parse(sql, read="postgres", error_level=ErrorLevel.RAISE)
        except SqlglotError:
            return sql

    statements = [stmt for stmt in statements if stmt is not None]
    if not statements:
        return sql

    any_modified = False
    rewritten_statements = []

    for stmt in statements:
        if isinstance(stmt, exp.Create):
            if _rewrite_create_table(stmt, exp):
                any_modified = True
            rewritten_statements.append(stmt)
        elif isinstance(stmt, exp.Alter):
            keep, modified = _rewrite_alter_table(stmt, exp)
            if modified:
                any_modified = True
            if keep:
                rewritten_statements.append(stmt)
        elif _is_noop_alter_command(stmt, exp):
            any_modified = True
        else:
            rewritten_statements.append(stmt)

    if not any_modified:
        return sql

    if not rewritten_statements:
        return _NOOP_SQL

    dialect = _postgres_dialect()
    return "; ".join(
        stmt.sql(dialect=dialect, unsupported_level=ErrorLevel.IGNORE)
        for stmt in rewritten_statements
    )
