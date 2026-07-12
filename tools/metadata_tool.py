"""Metadata discovery helpers for structured tables and documents.

Used by the `/metadata` API route to return available tables/columns and
document catalog information for clients to inspect.
"""

from agents.rag_agent import document_metadata
from tools.sql_tool import get_metadata


def describe_available_data() -> str:
    metadata = get_metadata()
    return "\n".join(f"- **{table}**: {', '.join(columns)}" for table, columns in metadata.items())


def discover_metadata() -> dict:
    return {"structured_tables": get_metadata(), "documents": document_metadata()}
