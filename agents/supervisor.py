"""Supervisor orchestrator.

The supervisor receives a normalized question and orchestrates the
specialist agents (SQL, RAG, web, coding, hybrid). It also manages
session history and produces transparent responses with assumptions and
validation metadata.
"""

from uuid import uuid4
from core.logger import get_logger

logger = get_logger(__name__)

from agents.coding_agent import generate_code_response
from agents.intent_classifier import classify
from agents.hybrid_agent import answer_hybrid
from agents.normalization import normalize
from agents.rag_agent import answer_from_documents, answer_from_documents_with_scores
from agents.sql_agent import answer_from_sql
from agents.web_agent import search_web
from agents.validator import validate_response
from memory.session_store import session_store
from tools.metadata_tool import describe_available_data


def _follow_up_suggestions(intent: str) -> list[str]:
    suggestions = {
        "structured": ["Show monthly revenue trend", "Which stores have the highest revenue?"],
        "unstructured": ["Show related sales data", "What documents are available for this domain?"],
        "hybrid": ["Show the monthly revenue trend", "Which document policy may explain this result?"],
        "web": ["Compare this with internal sales performance"],
        "coding": ["Generate a pandas chart for monthly revenue"],
    }
    return suggestions.get(intent, ["What can you do?", "What data is available?"])


def answer(question: str, session_id: str | None = None, document_filters: dict | None = None) -> dict:
    """Orchestrate specialised agents and return a transparent, citeable response."""
    session_id = session_id or str(uuid4())
    history = session_store.get(session_id)
    # Resolve a compact follow-up such as "what about Corona?" against the last user turn.
    effective_question = question
    if history and question.lower().startswith(("what about", "and ", "how about")):
        prior_questions = [turn["content"] for turn in history if turn["role"] == "user"]
        if prior_questions:
            effective_question = f"{prior_questions[-1]} {question}"
    effective_question = normalize(effective_question)
    logger.info("Effective question for session %s: %s", session_id, effective_question)
    intent = classify(effective_question, history)
    logger.info("Classified intent for session %s: %s", session_id, intent.name)
    document_filters = document_filters or {}
    domain = document_filters.get("domain")
    tags = set(document_filters.get("tags", []))
    modified_after = document_filters.get("modified_after")
    response: dict = {
        "session_id": session_id,
        "intent": intent.name,
        "agents_executed": [],
        "sources": [],
        "assumptions": [],
        "sql": None,
        "document_filters": {"domain": domain, "tags": sorted(tags), "modified_after": modified_after},
        "retry_count": 0,
    }

    if intent.name == "greeting":
        response["agents_executed"] = ["intent_classifier"]
        text = ("Hello! I can analyse the FMCG sales and inventory database, answer questions from "
                "internal business PDFs, provide current web context, and generate safe analysis code.")
    elif intent.name == "capabilities":
        response["agents_executed"] = ["intent_classifier"]
        text = ("I support revenue, product, store, inventory, customer and campaign analysis; document Q&A "
                "with citations; metadata discovery; limited web context; and code-generation help. "
                "Ask, for example: `Show the top 5 products by revenue`.")
    elif intent.needs_clarification:
        response["agents_executed"] = ["intent_classifier", "clarification_agent"]
        text = intent.clarification_question or "Could you provide more detail?"
    elif intent.name == "structured":
        response["agents_executed"] = ["intent_classifier", "sql_agent"]
        if "metadata" in effective_question or "available data" in effective_question:
            text = "Available data:\n" + describe_available_data()
        else:
            try:
                text, sql, _ = answer_from_sql(effective_question)
                response["sql"] = sql
                response["assumptions"].append("Results are from the prototype's synthetic FMCG SQLite data.")
            except ValueError as error:
                text = str(error)
                response["assumptions"].append("Hierarchy fallback: brand -> product, or region -> city -> store.")
    elif intent.name == "hybrid":
        response["agents_executed"] = ["intent_classifier", "sql_agent", "rag_agent", "hybrid_synthesizer"]
        try:
            text, sql, sources = answer_hybrid(effective_question, domain=domain, tags=tags, modified_after=modified_after)
            response["sql"] = sql
            response["sources"] = sources
            response["assumptions"].append("Structured figures are synthetic prototype data; document evidence is cited separately.")
            # Also compute a reranked list with confidence scores for document evidence
            try:
                _, _, ranking = answer_from_documents_with_scores(effective_question, domain=domain, tags=tags, modified_after=modified_after)
                response["document_ranking"] = ranking
            except Exception:
                response["document_ranking"] = []
        except ValueError as error:
            text = str(error)
    elif intent.name == "unstructured":
        response["agents_executed"] = ["intent_classifier", "rag_agent"]
        # Return evidence text, sources, and a per-source ranking with confidence scores
        try:
            text, sources, ranking = answer_from_documents_with_scores(effective_question, domain=domain, tags=tags, modified_after=modified_after)
            response["sources"] = sources
            response["document_ranking"] = ranking
        except Exception:
            # Fallback to the original API if the scoring helper fails
            text, sources = answer_from_documents(effective_question, domain=domain, tags=tags, modified_after=modified_after)
            response["sources"] = sources
    elif intent.name == "web":
        response["agents_executed"] = ["intent_classifier", "web_agent"]
        text, sources = search_web(question)
        response["sources"] = sources
        response["assumptions"].append("External web results are not validated against internal enterprise data.")
    elif intent.name == "coding":
        response["agents_executed"] = ["intent_classifier", "coding_agent"]
        text = generate_code_response(question)
    else:
        response["agents_executed"] = ["intent_classifier"]
        text = ("That request is outside this prototype's supported business domains. I can help with FMCG "
                "sales, products, stores, inventory, campaigns, internal documents, and limited web context.")

    response["answer"] = text
    response["validation"] = validate_response(response)
    # Retry document retrieval once without restrictive filters when citations are missing.
    if not response["validation"]["valid"] and intent.name in {"unstructured", "hybrid"} and (domain or tags or modified_after):
        response["retry_count"] = 1
        if intent.name == "hybrid":
            text, sql, sources = answer_hybrid(effective_question)
            response["sql"], response["sources"], response["answer"] = sql, sources, text
        else:
            text, sources = answer_from_documents(effective_question)
            response["sources"], response["answer"] = sources, text
        response["assumptions"].append("Document filters produced no evidence, so retrieval retried without filters.")
        response["validation"] = validate_response(response)
    if not response["validation"]["valid"]:
        response["answer"] += "\n\nNote: the response did not meet a quality check; please refine the question."
    response["follow_up_suggestions"] = _follow_up_suggestions(intent.name)
    # Aggregate a simple confidence metric from any document ranking we attached.
    try:
        ranking = response.get("document_ranking") or []
        if isinstance(ranking, list) and ranking:
            response["confidence"] = round(max(item.get("score", 0.0) for item in ranking), 3)
        else:
            # Fallback: if we have sources but no ranking, set confidence to 0.0
            response["confidence"] = 0.0
    except Exception:
        response["confidence"] = 0.0

    session_store.append(session_id, "user", question)
    session_store.append(session_id, "assistant", text)
    response["history_messages"] = len(session_store.get(session_id))
    return response
