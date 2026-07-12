"""
LangGraph Builder
"""

from langgraph.graph import END, START, StateGraph

from graph.state import AgentState

from agents.supervisor import answer


def supervisor_node(state: AgentState) -> dict:
    result = answer(state["question"], state.get("session_id"))
    return {"final_answer": result["answer"], "sources": result["sources"], "intent": result["intent"]}


builder = StateGraph(AgentState)
builder.add_node("supervisor", supervisor_node)
builder.add_edge(START, "supervisor")
builder.add_edge("supervisor", END)
graph = builder.compile()
