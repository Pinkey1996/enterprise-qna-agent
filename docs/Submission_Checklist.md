# Assessment requirement checklist

| Requirement | Evidence in this repository |
| --- | --- |
| FMCG datasets with overlapping entities | `datasets/` contains sales, products, stores, inventory, campaigns, customers, employees, suppliers; shared products/brands appear in the PDFs. |
| Documents with overlapping themes | `documents/` covers sales, pricing, inventory, marketing, supply chain, recalls, and feedback. |
| Structured retrieval | `agents/sql_agent.py`, `tools/sql_tool.py`, `tools/sql_guard.py` |
| Unstructured retrieval with citations | `agents/rag_agent.py` returns cited PDF filenames |
| Internet search | `agents/web_agent.py` uses DuckDuckGo's public instant-answer API |
| Coding specialist | `agents/coding_agent.py` supplies reproducible pandas analysis code without executing arbitrary input |
| Main-agent synthesis | `agents/supervisor.py`, including hybrid SQL + document answers |
| Single/multi-turn conversation | `memory/session_store.py`; SQLite-backed bounded session history and follow-up expansion |
| Greeting, capability, out-of-scope, clarification | `agents/intent_classifier.py` and supervisor responses |
| Aliases, abbreviations, typos, mixed language | `agents/normalization.py`; production extension is documented |
| SQL safety | Only one read-only `SELECT`/`WITH` statement passes `tools/sql_guard.py` |
| Hybrid retrieval and metadata | `agents/hybrid_agent.py`, `GET /metadata`, document domain/tag catalog |
| Validation, retry/quality design | `agents/validator.py` validates answer/citation/SQL traces; filtered document retrieval retries once without restrictive filters |
| Tables and unit-aware presentation | Structured responses use Markdown tables, `Revenue (INR)`, units, and percentage-change labels |
| Temporal/hierarchy analysis | Month-over-month/year-over-year percentage change; brand -> product and region -> city -> store hierarchy fallback |
| README, docs, notebook | `README.md`, `docs/`, `notebook/Enterprise_AI_Demo.ipynb` |
| Cost/latency/model trade-offs | `docs/Cost_Analysis.md` and `docs/Tradeoffs.md` |
| Docker | `Dockerfile` and `.dockerignore` |
| Public GitHub link | Create an empty GitHub repository, then push this completed local folder; the installed connector can manage an existing repository but cannot create one. |
