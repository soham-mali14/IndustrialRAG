# Phase 5 — RAG

Implemented:

- Query validation
- FAISS-backed retrieval layer
- Top-K retrieval
- Similarity threshold support
- Bounded context construction
- Source/citation metadata
- RAG pipeline:
  Query -> Retrieval -> Context -> Sources
- Unit tests using a fake retriever

This phase deliberately keeps LLM generation separate. The retrieval and
citation layer is ready for the LLM integration phase.
