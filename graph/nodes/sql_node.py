from agents.sql_agent import generate_sql as deterministic_generate_sql


def generate_sql(question: str):
    """Compatibility node: use the guarded deterministic SQL planner."""
    return deterministic_generate_sql(question)
