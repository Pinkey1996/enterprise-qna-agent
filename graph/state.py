"""
State shared across all LangGraph nodes.
"""

from typing import TypedDict, List, Optional


class AgentState(TypedDict):

    session_id: Optional[str]

    # Original question
    question: str

    # Conversation history
    messages: List[dict]

    # Intent detected
    intent: Optional[str]

    # Clarification
    clarification_needed: bool

    clarification_question: Optional[str]

    # SQL
    sql_query: Optional[str]

    sql_result: Optional[str]

    # RAG
    rag_result: Optional[str]

    # Web Search
    web_result: Optional[str]

    # Coding
    code_result: Optional[str]

    # Sources
    sources: List[str]

    # Final Response
    final_answer: Optional[str]
