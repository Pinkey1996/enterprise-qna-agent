# Enterprise Multi-Agent AI Assistant

## Features

- Multi-Agent Architecture (LangGraph)
- SQL Agent
- RAG Agent
- Hybrid Retrieval
- FastAPI REST API
- Streamlit UI
- Metadata Filtering
- SQL Safety
- Conversation Memory
- Evaluation Framework
- Docker Support

# Enterprise FMCG QnA Agent

A runnable multi-agent prototype for the AI Engineer assessment. It answers business questions from synthetic FMCG structured data, internal PDF documents, a limited web lookup, and a safe code-generation helper.

## What is implemented

- **Structured-data agent**: turns supported questions into deterministic, read-only SQLite queries and markdown tables.
- **Document agent**: retrieves internal PDF evidence and returns document filenames as citations. It supports optional vector-based retrieval from a persisted Chroma index when `USE_VECTOR_DB=true`, with a safe lexical fallback.
- **Web agent**: provides a dependency-free public-web fallback for current-context questions.
- **Coding agent**: returns reproducible pandas starter code without executing user input.
- **Supervisor**: validates intent, asks for missing context, invokes a specialist, records assumptions, and preserves bounded session history.
- **Safety**: allows only one `SELECT`/`WITH` SQL statement and blocks write/administrative keywords.

The FMCG entities overlap across `datasets/` and `documents/`: brands/products, sales, pricing, campaigns, inventory, supply chain, and customer feedback.

The agent also supports hybrid questions such as `Why did Corona sales change?`: it returns measured SQL results and relevant internal-document context in one response. Common aliases (`bud`, `stock`, `turnover`), a small set of typo corrections, and Spanish business terms (`ventas`, `ingresos`, `inventario`) are normalised before routing.

## Run it

```powershell
.\\venv\\Scripts\\python.exe -m uvicorn app:app --reload
```

Open `http://127.0.0.1:8000/docs`, use `POST /chat`, and send either a single-question payload:

```json
{"question": "Show top 5 products by revenue", "session_id": "demo"}
```

or a chat-style payload:

```json
{
	"messages": [
		{"role": "system", "content": "You are an assistant."},
		{"role": "user", "content": "Show top 5 products by revenue"}
	],
	"session_id": "demo"
}
```

Try `Show inventory stock`, `Why is there a product recall?`, `What data is available?`, and `What can you do?`.

Use `GET /metadata` to discover the tables/columns plus document domains and tags. The response includes a validation report; document and hybrid responses must include citations, while data and hybrid responses must include their SQL trace.

`POST /chat` also accepts optional `document_domain`, `document_tags`, and `document_modified_after` fields. For example, submit `{"question":"Why is there a product recall?", "document_domain":"quality", "document_tags":["recall"]}` in Swagger. The response includes `agents_executed`, `follow_up_suggestions`, and `retry_count` so orchestration and quality recovery are transparent.

Optional UI:

```powershell
.\\venv\\Scripts\\python.exe -m streamlit run ui\\streamlit_app.py
```

Run in Docker:

```powershell
docker build -t enterprise-qna-agent .
docker run --rm -p 8000:8000 enterprise-qna-agent
```

## Lifecycle

`question + session -> intent validation / clarification -> SQL | PDF retrieval | web | code -> answer + citations/SQL + assumptions + memory`

See [Architecture](docs/Architecture.md), [Design Decisions](docs/Design_Decisions.md), [Cost Analysis](docs/Cost_Analysis.md), and [Evaluation](docs/Evaluation.md). The walkthrough is `notebook/Enterprise_AI_Demo.ipynb`.

For a requirement-by-requirement handoff, see [Submission Checklist](docs/Submission_Checklist.md).

## Production next steps

The prototype favours a reliable, offline demo over unrestricted autonomy. Production should add constrained LLM SQL with a schema allow-list, managed hybrid retrieval, Redis-backed memory, authentication and row-level authorization, trusted search, observability, and evaluation gates.
