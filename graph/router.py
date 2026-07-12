"""
Enterprise Intent Router
"""

from graph.state import AgentState


def route(state: AgentState):

    question = state["question"].lower()

    tools = []

    if any(
        word in question
        for word in [
            "sales",
            "revenue",
            "customer",
            "inventory",
            "store",
            "product",
            "campaign"
        ]
    ):
        tools.append("sql")

    if any(
        word in question
        for word in [
            "why",
            "report",
            "policy",
            "strategy",
            "marketing",
            "recall",
            "feedback"
        ]
    ):
        tools.append("rag")

    if any(
        word in question
        for word in [
            "latest",
            "today",
            "news"
        ]
    ):
        tools.append("web")

    if any(
        word in question
        for word in [
            "python",
            "chart",
            "plot",
            "code"
        ]
    ):
        tools.append("code")

    if not tools:
        tools.append("general")

    return tools