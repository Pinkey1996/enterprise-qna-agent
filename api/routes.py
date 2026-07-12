"""API routes for the Enterprise QnA Agent.

This module exposes the `/health`, `/metadata`, and `/chat` endpoints.
`/chat` is the primary endpoint and accepts either a simple `question`
or a chat-style `messages` array (role/content) as required by the
assignment specification.
"""

from fastapi import APIRouter, Body
from pydantic import BaseModel, Field

from agents.supervisor import answer
from agents.validator import validate_response
from tools.metadata_tool import discover_metadata
from fastapi import HTTPException
from core.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["qna"])


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    session_id: str | None = None
    document_domain: str | None = Field(default=None, description="Optional document domain, e.g. sales, inventory, pricing")
    document_tags: list[str] = Field(default_factory=list, description="Optional document tags, e.g. [\"recall\", \"quality\"]")
    document_modified_after: str | None = Field(default=None, description="Optional ISO date filter, e.g. 2026-01-01")


class ChatMessage(BaseModel):
    role: str = Field(..., description="Role of the message sender, e.g. user, assistant, system")
    content: str = Field(..., description="Message content")


class ChatRequest(BaseModel):
    # Accept either a single question (for backward compatibility) or a
    # list of chat-style messages for richer context.
    question: str | None = Field(default=None, description="Optional single question string (backwards compatibility)")
    messages: list[ChatMessage] | None = None
    session_id: str | None = None
    document_domain: str | None = Field(default=None, description="Optional document domain, e.g. sales, inventory, pricing")
    document_tags: list[str] = Field(default_factory=list, description="Optional document tags, e.g. [\"recall\", \"quality\"]")
    document_modified_after: str | None = Field(default=None, description="Optional ISO date filter, e.g. 2026-01-01")


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/metadata")
def metadata() -> dict:
    """Discover available tables, fields, document domains, and document tags."""
    return discover_metadata()


@router.post(
    "/chat",
    response_model=dict,
    summary="Chat endpoint for QnA and code generation",
    response_description="Agent response including answer, sources, and confidence",
)
def chat(request: ChatRequest = Body(..., examples={
    "coding_request": {
        "summary": "Coding request example",
        "value": {
            "messages": [
                {"role": "system", "content": "You are an assistant."},
                {"role": "user", "content": "Write Python code to plot monthly revenue by product"}
            ],
            "session_id": "demo",
            "document_domain": None,
            "document_tags": [],
            "document_modified_after": None,
        }
    },
    "structured_request": {
        "summary": "Structured SQL request example",
        "value": {
            "messages": [
                {"role": "system", "content": "You are an assistant."},
                {"role": "user", "content": "Show top 5 products by revenue"}
            ],
            "session_id": "demo",
            "document_domain": None,
            "document_tags": [],
            "document_modified_after": None,
        }
    }
})) -> dict:
    """Accept chat-style messages and route to the supervisor.

    The supervisor works with a single question string; for chat we use the
    last message with role 'user' as the effective question. The session_id
    is preserved when provided.
    """
    # Determine effective question: prefer `question` (backwards compat), else last user message
    effective_question = None
    if request.question is not None:
        # preserve previous behaviour: explicit empty question should be rejected
        if not request.question.strip():
            raise HTTPException(status_code=422, detail="question must be a non-empty string")
        effective_question = request.question.strip()
    elif request.messages:
        user_messages = [m for m in request.messages if m.role.lower() == "user" and m.content.strip()]
        if user_messages:
            effective_question = user_messages[-1].content

    if not effective_question:
        return {"error": "No question provided; include a `question` or a user `messages` entry."}
    logger.info("Chat request session=%s question=%s", request.session_id, effective_question)
    result = answer(
        effective_question,
        request.session_id,
        {"domain": request.document_domain, "tags": request.document_tags, "modified_after": request.document_modified_after},
    )
    eval_report = validate_response(result)
    result["evaluator"] = {
        "status": "passed" if eval_report["valid"] else "failed",
        "checks": eval_report["checks"],
    }
    return result
