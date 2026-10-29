from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from config.settings import DEFAULT_TOP_K, FAISS_DIR
from rag.vector_store import FAISSVectorStore


class RAGRetriever:
    """Retrieval layer that searches the Phase 4 FAISS vector store."""

    def __init__(
        self,
        store: FAISSVectorStore | None = None,
        index_path: Path | None = None,
        metadata_path: Path | None = None,
    ) -> None:
        self.store = store or FAISSVectorStore(
            index_path=index_path or FAISS_DIR / "industrialrag.index",
            metadata_path=metadata_path
            or FAISS_DIR / "industrialrag_metadata.json",
        )

    
    def retrieve(self,query: str,top_k: int = DEFAULT_TOP_K,similarity_threshold: float = 0.0,machine_id: str | None = None,) -> List[Dict[str, Any]]:
        """Retrieve relevant chunks, optionally limited to one machine."""
        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        if machine_id is not None and not machine_id.strip():
            raise ValueError("machine_id cannot be empty.")

        if not self.store.is_ready:
            self.store.load()

        if machine_id is None:
            return self.store.search(
                query=query,
                top_k=top_k,
                similarity_threshold=similarity_threshold,
            )

        return self.store.search(
            query=query,
            top_k=top_k,
            similarity_threshold=similarity_threshold,
            machine_id=machine_id.strip(),
        )

