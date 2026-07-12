# Trade-offs

This prototype chooses deterministic routing and SQL templates so it runs reliably without external model calls. That improves reproducibility and SQL safety, but it supports fewer phrasings than an LLM planner. Lexical PDF retrieval is inexpensive and transparent, but vector/hybrid retrieval would be more robust to synonyms and multilingual questions. In production, apply a small model for routing and synthesis, reserve a stronger model for complex planning, and keep deterministic validators at every tool boundary.
