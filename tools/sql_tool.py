"""SQLite helper utilities for executing and describing the prototype database.

This module centralises connection handling and returns JSON-serialisable
rows for the SQL agent. All queries are validated by `tools.sql_guard`.
"""

import sqlite3
from pathlib import Path
from typing import Any

from tools.sql_guard import validate_sql

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = BASE_DIR / "database" / "enterprise.db"

def get_schema():
    """Return a compact, model-friendly view of the available SQLite tables."""
    connection = sqlite3.connect(DATABASE_PATH)
    try:
        rows = connection.execute(
            "SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        ).fetchall()
    finally:
        connection.close()
    return "\n\n".join(sql for _, sql in rows if sql)


def execute_query(sql: str) -> list[dict[str, Any]]:
    """Execute one validated read-only query and return JSON-serialisable rows."""
    validate_sql(sql)
    connection = sqlite3.connect(DATABASE_PATH)
    try:
        connection.row_factory = sqlite3.Row
        cursor = connection.execute(sql)
        rows = [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()
    return rows


def get_metadata() -> dict[str, list[str]]:
    """Expose tables and columns for metadata-discovery questions."""
    connection = sqlite3.connect(DATABASE_PATH)
    try:
        tables = [row[0] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )]
        metadata = {
            table: [column[1] for column in connection.execute(f'PRAGMA table_info("{table}")')]
            for table in tables
        }
    finally:
        connection.close()
    return metadata
