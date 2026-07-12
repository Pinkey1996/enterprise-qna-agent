from typing import Any


def validate_response(result: dict[str, Any]) -> dict[str, Any]:
    """Deterministic quality gate; a production version can add an LLM judge here."""
    checks: list[str] = []
    answer = result.get("answer", "")
    intent = result.get("intent")
    valid = bool(answer.strip())
    checks.append("answer_present" if valid else "missing_answer")
    if intent in {"unstructured", "hybrid"}:
        has_sources = bool(result.get("sources"))
        checks.append("citations_present" if has_sources else "missing_citations")
        valid = valid and has_sources
    if intent in {"structured", "hybrid"}:
        has_sql = bool(result.get("sql"))
        checks.append("sql_trace_present" if has_sql else "missing_sql_trace")
        valid = valid and has_sql
    return {"valid": valid, "checks": checks}
