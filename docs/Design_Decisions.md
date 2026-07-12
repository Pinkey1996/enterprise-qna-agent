# Design decisions

## Deterministic first, LLM-ready second

The assessment calls for agentic workflows, but a reviewer must be able to run a demo without an API key, model variability, or an embedding download. The supervisor and tool boundaries are real and runnable, while the existing `llm/` and prompt modules provide an extension point for model-backed synthesis.

## Why multiple agents

Structured data, PDFs, web facts, and code have different trust and safety requirements. SQL is constrained and audited; PDF answers carry citations; web facts are labelled external; coding returns text rather than executing arbitrary input. One all-purpose agent would blur those controls.

## Memory optimisation

`SessionStore` stores only the latest 12 messages per session. This preserves immediate follow-up context while preventing unbounded token growth. In production, summarize older turns and persist encrypted session data in Redis or a database.

## Semantic, temporal, and hierarchy questions

The deterministic prototype handles common business aliases, typo fixes, Spanish business terms, year/month comparison templates, and product/brand to store/region views. Production should add model-driven intent extraction, broader multilingual embeddings, a KPI semantic layer, fiscal-period logic, and governed hierarchy roll-ups.
