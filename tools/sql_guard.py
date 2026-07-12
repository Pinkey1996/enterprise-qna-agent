"""
SQL Safety Guard
"""

import re


FORBIDDEN_KEYWORDS = {
    "DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE", "CREATE",
    "ATTACH", "DETACH", "PRAGMA", "VACUUM", "REINDEX", "REPLACE",
}


def validate_sql(query: str) -> bool:
    """
    Allows only read-only SQL.
    """

    if not query or not query.strip():
        raise ValueError("SQL query cannot be empty")

    normalized = query.strip().rstrip(";")
    if ";" in normalized:
        raise ValueError("Only one SQL statement is allowed")
    if not re.match(r"^(SELECT|WITH)\b", normalized, flags=re.IGNORECASE):
        raise ValueError("Only SELECT or WITH queries are allowed")

    tokens = set(re.findall(r"\b[A-Z]+\b", normalized.upper()))
    forbidden = tokens & FORBIDDEN_KEYWORDS
    if forbidden:
        raise ValueError(f"Unsafe SQL detected: {sorted(forbidden)[0]}")

    return True
