# Architecture

The agent is a supervisor with four narrow specialists. Narrow tools make the response path easy to inspect and prevent a general-purpose model from receiving unnecessary access.

`FastAPI /ask -> Supervisor -> intent classifier -> SQL agent / PDF retrieval / hybrid agent / web agent / coding agent -> response validator -> answer (citations, SQL, assumptions, session id)`

`agents/supervisor.py` is the orchestration boundary. It loads bounded history for the supplied `session_id`, classifies the request, calls a specialist, and records both turns. No specialist mutates enterprise data.

For structured requests, `agents/sql_agent.py` selects an audited SQL template and `tools/sql_guard.py` rejects multi-statement, non-`SELECT`/`WITH`, and administrative/write queries before `tools/sql_tool.py` opens SQLite. This gives a working natural-language-to-analytics prototype without giving an LLM raw database authority.

For document requests, `agents/rag_agent.py` extracts PDF text and scores sentences using query terms. It returns document filenames as citations. When `USE_VECTOR_DB` is enabled and a persisted Chroma index exists, the same agent first attempts embedding-based retrieval; otherwise it falls back to the lexical PDF search. The existing Chroma ingestion modules are kept as the provider-scale path, while the lexical fallback keeps a new checkout runnable without downloading an embedding model.

Hybrid questions call both the SQL and document specialists. Document metadata is held in a small catalog of domains and tags and is exposed through `GET /metadata`; this is the prototype version of document filtering and metadata discovery. `agents/validator.py` enforces a response contract: an answer must be present, document/hybrid routes require citations, and SQL/hybrid routes require a SQL trace.

The graph in `graph/builder.py` exposes the same supervisor as a compiled LangGraph graph. FastAPI is the primary runnable interface; Streamlit is an optional presentation layer.
