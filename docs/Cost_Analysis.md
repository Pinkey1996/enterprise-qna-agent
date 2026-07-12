# Cost, latency, and model trade-offs

| Component | Prototype choice | Production trade-off |
| --- | --- | --- |
| Intent routing | Rules | Small model classifier improves language coverage at a token cost |
| SQL | Audited templates | Constrained LLM SQL supports broader questions but needs validation and retries |
| Documents | Lexical PDF retrieval | Embeddings + hybrid BM25/vector search improves recall at indexing and storage cost |
| Synthesis | Template response | Small LLM improves narrative; use a large model only for complex synthesis |
| Memory | In process, 12 turns | Redis plus summarisation supports scale but adds infrastructure |

Expected local latency is dominated by PDF extraction for document questions; SQLite is typically sub-second. A production interactive budget can target p50 under 2 seconds by parallelising safe metadata lookups, caching retrieval results, limiting context, and imposing tool timeouts. Cache intent, metadata, popular KPI queries, and embeddings; never cache across authorization scopes.
