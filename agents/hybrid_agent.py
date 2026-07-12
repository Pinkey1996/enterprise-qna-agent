"""Hybrid agent: combine structured SQL results with document context.

Some business questions require both measured facts (SQL) and narrative
context from internal documents (RAG). This module synthesises both
into a single transparent response.
"""

from agents.rag_agent import answer_from_documents
from agents.sql_agent import answer_from_sql


def answer_hybrid(question: str, domain: str | None = None, tags: set[str] | None = None, modified_after: str | None = None) -> tuple[str, str | None, list[str]]:
    """Combine measured facts and policy/context when a question needs both."""
    sql_answer, sql, _ = answer_from_sql(question)
    document_answer, sources = answer_from_documents(question, domain=domain, tags=tags, modified_after=modified_after)
    answer = (
        "## Structured data\n" + sql_answer +
        "\n\n## Supporting document context\n" + document_answer
    )
    return answer, sql, sources
