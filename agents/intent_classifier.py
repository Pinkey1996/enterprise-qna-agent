"""Intent classification for routing user requests to specialist agents.

This module implements lightweight rule-based intent detection used by
the supervisor to choose the appropriate agent (structured, unstructured,
hybrid, web, coding, etc.).
"""

from dataclasses import dataclass

from agents.normalization import normalize
from core.logger import get_logger

logger = get_logger(__name__)


GREETINGS = {"hi", "hello", "hey", "good morning", "good afternoon"}
DATA_WORDS = {"sales", "revenue", "inventory", "stock", "customer", "product", "store", "campaign", "supplier", "employee", "budget", "quantity"}
DOC_WORDS = {"policy", "report", "strategy", "recall", "feedback", "why", "explain"}
WEB_WORDS = {"latest", "today", "news", "current", "market trend"}
HYBRID_WORDS = {"why did", "why has", "explain sales", "impact", "reason for"}


@dataclass
class Intent:
    name: str
    needs_clarification: bool = False
    clarification_question: str | None = None


def classify(question: str, history: list[dict[str, str]] | None = None) -> Intent:
    normalized = normalize(question)
    logger.info("Classifying intent for question: %s", question)
    logger.debug("Normalized question: %s", normalized)
    if normalized in GREETINGS or (len(normalized.split()) <= 3 and any(g in normalized for g in GREETINGS)):
        return Intent("greeting")
    if any(phrase in normalized for phrase in ("what can you", "help", "capabilities")):
        return Intent("capabilities")
    if len(normalized) < 4:
        return Intent("clarification", True, "Could you share the KPI, entity, and period you want to analyse?")
    if any(word in normalized for word in WEB_WORDS):
        return Intent("web")
    # Code requests can mention revenue/sales, so they must be classified before data terms.
    if any(word in normalized for word in ("python", "code", "chart", "plot")):
        return Intent("coding")
    if any(phrase in normalized for phrase in HYBRID_WORDS) and any(word in normalized for word in DATA_WORDS):
        return Intent("hybrid")
    if any(word in normalized for word in DOC_WORDS):
        return Intent("unstructured")
    if any(word in normalized for word in DATA_WORDS):
        if normalized in DATA_WORDS or normalized.endswith(" sales"):
            return Intent("structured", True, "Which product, store, region, and time period should I use?")
        return Intent("structured")
    return Intent("out_of_scope")
