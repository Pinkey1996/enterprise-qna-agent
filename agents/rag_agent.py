"""Lightweight RAG (document retrieval) agent.

This module implements lexical retrieval from a set of internal PDFs and
returns sentence-level evidence with filename citations. It is kept simple
for the offline assessment and provides filters by domain, tags, and date.
If `USE_VECTOR_DB` is enabled, this module first attempts to retrieve
context from an existing Chroma vector index and falls back to lexical
PDF retrieval when the index is unavailable or unavailable.
"""

from pathlib import Path
import re
from datetime import datetime, timezone

from pypdf import PdfReader

from config.settings import DOCUMENTS_PATH, USE_VECTOR_DB
from core.logger import get_logger

logger = get_logger(__name__)

try:
    from vectordb.retriever import retrieve_documents
except ImportError:
    retrieve_documents = None


DOCUMENT_CATALOG = {
    "annual_business_review.pdf": {"domain": "sales", "tags": {"sales", "revenue", "product", "brand"}},
    "customer_feedback.pdf": {"domain": "customer", "tags": {"customer", "feedback", "quality"}},
    "inventory_policy.pdf": {"domain": "inventory", "tags": {"inventory", "stock", "warehouse"}},
    "marketing_strategy.pdf": {"domain": "marketing", "tags": {"campaign", "marketing", "brand"}},
    "pricing_strategy.pdf": {"domain": "pricing", "tags": {"price", "pricing", "revenue"}},
    "product_recall.pdf": {"domain": "quality", "tags": {"recall", "quality", "product"}},
    "quarterly_sales_report.pdf": {"domain": "sales", "tags": {"sales", "quarter", "revenue"}},
    "supply_chain_report.pdf": {"domain": "supply_chain", "tags": {"supplier", "supply", "inventory"}},
}


def _retrieve_with_vector_db(question: str) -> tuple[str, list[str]] | None:
    if not USE_VECTOR_DB or retrieve_documents is None:
        return None

    try:
        docs = retrieve_documents(question)
    except Exception:
        return None

    if not docs:
        return None

    sources = []
    evidence_parts = []
    for doc in docs:
        metadata = getattr(doc, "metadata", {}) or {}
        source = metadata.get("source") or getattr(doc, "source", None)
        if source:
            try:
                sources.append(Path(source).name)
            except Exception:
                sources.append(str(source))
        else:
            sources.append("unknown")
        content = getattr(doc, "page_content", None) or getattr(doc, "content", None) or ""
        if content:
            evidence_parts.append(content.strip())

    sources = list(dict.fromkeys(sources))
    if not evidence_parts:
        return None

    logger.info("Vector DB retrieved %d documents for question", len(sources))
    return " ".join(evidence_parts), sources


def answer_from_documents(question: str, limit: int = 3, domain: str | None = None, tags: set[str] | None = None, modified_after: str | None = None) -> tuple[str, list[str]]:
    """Document retrieval with optional vector search and a lexical fallback."""
    vector_result = _retrieve_with_vector_db(question)
    if vector_result is not None:
        # Keep compatibility: return (evidence, sources)
        return vector_result

    terms = {word for word in re.findall(r"[a-zA-Z]{3,}", question.lower())
             if word not in {"what", "with", "from", "that", "this", "about", "have", "why"}}
    matches: list[tuple[int, str, str]] = []
    for pdf in Path(DOCUMENTS_PATH).glob("*.pdf"):
        metadata = DOCUMENT_CATALOG.get(pdf.name, {"domain": "general", "tags": set()})
        if domain and metadata["domain"] != domain:
            continue
        if tags and not (tags & metadata["tags"]):
            continue
        modified_at = datetime.fromtimestamp(pdf.stat().st_mtime, tz=timezone.utc).date().isoformat()
        if modified_after and modified_at < modified_after:
            continue
        text = " ".join(page.extract_text() or "" for page in PdfReader(str(pdf)).pages)
        sentences = re.split(r"(?<=[.!?])\s+", text.replace("\n", " "))
        for sentence in sentences:
            score = sum(term in sentence.lower() for term in terms)
            if score:
                matches.append((score, pdf.name, sentence.strip()))
    matches.sort(key=lambda item: item[0], reverse=True)
    best = matches[:limit]
    if not best:
        available = ", ".join(sorted({value["domain"] for value in DOCUMENT_CATALOG.values()}))
        return ("I could not find supporting information in the requested documents. "
                f"Try a broader filter or one of these business domains: {available}.", [])
    sources = list(dict.fromkeys(name for _, name, _ in best))
    evidence = " ".join(sentence for _, _, sentence in best)
    # Build a simple ranking for these results with normalized confidence scores
    raw_scores = [score for score, _, _ in best]
    max_score = max(raw_scores) if raw_scores else 1
    ranking = []
    for score, name, sentence in best:
        conf = round(float(score) / float(max_score), 3) if max_score else 0.0
        ranking.append({"source": name, "score": conf, "excerpt": sentence})
    logger.info("Lexical retrieval found %d matching sentences (top=%d)", len(matches), len(best))
    # For backward compatibility return evidence and sources; ranking can be requested via helper
    return evidence, sources


def answer_from_documents_with_scores(question: str, limit: int = 3, domain: str | None = None, tags: set[str] | None = None, modified_after: str | None = None) -> tuple[str, list[str], list[dict]]:
    """Like `answer_from_documents` but also returns a `ranking` list with confidence scores.

    Returns: (evidence_text, sources, ranking[])
    ranking[] items: {source, score, excerpt}
    """
    # Try vector DB first; if available, attempt to extract similarities
    vector_result = None
    if USE_VECTOR_DB and retrieve_documents is not None:
        try:
            docs = retrieve_documents(question)
            if docs:
                # Map docs to (score, name, excerpt) - vectordb may not provide scores; fallback to lexical measure
                items = []
                for doc in docs:
                    metadata = getattr(doc, "metadata", {}) or {}
                    source = metadata.get("source") or getattr(doc, "source", None) or "unknown"
                    try:
                        src_name = Path(source).name
                    except Exception:
                        src_name = str(source)
                    content = getattr(doc, "page_content", None) or getattr(doc, "content", None) or ""
                    # approximate score by counting query term matches
                    terms = {w for w in re.findall(r"[a-zA-Z]{3,}", question.lower())}
                    raw = sum(t in content.lower() for t in terms)
                    items.append((raw, src_name, content.strip()))
                items.sort(key=lambda it: it[0], reverse=True)
                if not items:
                    vector_result = None
                else:
                    top = items[:limit]
                    sources = list(dict.fromkeys(name for _, name, _ in top))
                    evidence = " ".join(content for _, _, content in top)
                    max_score = max(score for score, _, _ in top) or 1
                    ranking = [{"source": name, "score": round(float(score) / float(max_score), 3), "excerpt": (excerpt[:300] + "...") if len(excerpt) > 300 else excerpt} for score, name, excerpt in top]
                    logger.info("Vector DB ranking computed for %d items", len(ranking))
                    return evidence, sources, ranking
        except Exception:
            logger.exception("Vector DB retrieval failed; falling back to lexical search")

    # Fallback to lexical (same algorithm as before, but return a ranking)
    terms = {word for word in re.findall(r"[a-zA-Z]{3,}", question.lower())
             if word not in {"what", "with", "from", "that", "this", "about", "have", "why"}}
    matches: list[tuple[int, str, str]] = []
    for pdf in Path(DOCUMENTS_PATH).glob("*.pdf"):
        metadata = DOCUMENT_CATALOG.get(pdf.name, {"domain": "general", "tags": set()})
        if domain and metadata["domain"] != domain:
            continue
        if tags and not (tags & metadata["tags"]):
            continue
        modified_at = datetime.fromtimestamp(pdf.stat().st_mtime, tz=timezone.utc).date().isoformat()
        if modified_after and modified_at < modified_after:
            continue
        text = " ".join(page.extract_text() or "" for page in PdfReader(str(pdf)).pages)
        sentences = re.split(r"(?<=[.!?])\s+", text.replace("\n", " "))
        for sentence in sentences:
            score = sum(term in sentence.lower() for term in terms)
            if score:
                matches.append((score, pdf.name, sentence.strip()))
    matches.sort(key=lambda item: item[0], reverse=True)
    best = matches[:limit]
    if not best:
        available = ", ".join(sorted({value["domain"] for value in DOCUMENT_CATALOG.values()}))
        return ("I could not find supporting information in the requested documents. "
                f"Try a broader filter or one of these business domains: {available}.", [], [])
    sources = list(dict.fromkeys(name for _, name, _ in best))
    evidence = " ".join(sentence for _, _, sentence in best)
    raw_scores = [score for score, _, _ in best]
    max_score = max(raw_scores) if raw_scores else 1
    ranking = []
    for score, name, sentence in best:
        conf = round(float(score) / float(max_score), 3) if max_score else 0.0
        ranking.append({"source": name, "score": conf, "excerpt": sentence})
    logger.info("Lexical ranking computed with %d items", len(ranking))
    return evidence, sources, ranking


def document_metadata() -> dict[str, dict]:
    metadata = {}
    for name, value in DOCUMENT_CATALOG.items():
        path = Path(DOCUMENTS_PATH) / name
        metadata[name] = {
            "domain": value["domain"],
            "tags": sorted(value["tags"]),
            "modified_at": datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc).date().isoformat(),
        }
    return metadata
