# Phase 7 — Source Citations

Phase 7 makes retrieved document sources explicit and structured.

Added:
- `rag/citations.py`: structured `[S1]`, `[S2]` citations from retrieved metadata.
- `rag/answer_formatter.py`: appends a `Sources:` section.
- `rag/generator.py`: returns structured citations and source labels.
- `tests/test_phase7.py`: citation and generator tests.

Flow: Query → RAG Retrieval → Retrieved metadata → Citation Builder → LLM → Answer + Sources.

The citation layer only uses metadata already present in retrieved chunks; it does not invent document names, pages, sections, or machine IDs.

## Phase 6 compatibility
`GeneratedAnswer.answer` remains the raw LLM answer so all Phase 6 callers remain compatible. `GeneratedAnswer.cited_answer` contains the same answer with the Phase 7 `Sources:` section appended.
