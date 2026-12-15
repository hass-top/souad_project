"""NADA Flask - Raw SQL helpers using SQLAlchemy (compatible with SQLite & PostgreSQL).

Provides execute() and query() helpers with %s-style placeholders (like psycopg),
automatically converted to SQLAlchemy named parameters. Works with both SQLite
(for testing) and PostgreSQL (production).
"""
import re
from typing import Any, Optional

from sqlalchemy import text

from app.database import db  # SQLAlchemy instance


_param_counter = re.compile(r"%s")


def _convert(sql: str, params: tuple) -> tuple[str, dict]:
    """Convert %s placeholders to :p0, :p1, ... named parameters."""
    if not params:
        return sql, {}
    parts = sql.split("%s")
    named: dict[str, Any] = {}
    result = parts[0]
    for i, part in enumerate(parts[1:]):
        result += f":p{i}" + part
        named[f"p{i}"] = params[i]
    return result, named


def execute(sql: str, params: tuple = (), returning: bool = False, one: bool = False) -> Any:
    """Execute a write (INSERT/UPDATE/DELETE) statement.

    Args:
        sql: SQL string with %s placeholders.
        params: Tuple of parameters.
        returning: If True, fetch and return returned rows.
        one: If True with returning, return a single row dict.

    Returns:
        Row count (int) unless returning=True, then list of dicts or single dict.
    """
    named_sql, named_params = _convert(sql, params)
    result = db.session.execute(text(named_sql), named_params)
    db.session.commit()
    if returning:
        if one:
            row = result.fetchone()
            return dict(row._mapping) if row else None
        rows = result.fetchall()
        return [dict(r._mapping) for r in rows]
    return result.rowcount


def query(sql: str, params: tuple = (), one: bool = False) -> Any:
    """Execute a read (SELECT) statement.

    Args:
        sql: SQL string with %s placeholders.
        params: Tuple of parameters.
        one: If True, return a single row dict or None.

    Returns:
        List of dicts, or single dict/None if one=True.
    """
    named_sql, named_params = _convert(sql, params)
    result = db.session.execute(text(named_sql), named_params)
    if one:
        row = result.fetchone()
        return dict(row._mapping) if row else None
    rows = result.fetchall()
    return [dict(r._mapping) for r in rows]