
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Dict, List

from config.settings import DEFAULT_TOP_K
from database.db import get_session
from database.repository import get_machine
from rag.context_builder import build_context, build_sources
from rag.retriever import RAGRetriever


@dataclass
class RAGResult:
    """Result of the retrieval/context stage of RAG."""

    query: str
    context: str
    sources: List[Dict[str, Any]]
    retrieved_chunks: List[Dict[str, Any]]
    machine_id: str | None = None


class RAGPipeline:
    """RAG pipeline: query -> retrieval -> context -> sources."""

    def __init__(
        self,
        retriever: RAGRetriever | None = None,
        machine_exists: Callable[[str], bool] | None = None,
    ) -> None:
        self.retriever = retriever or RAGRetriever()
        self._machine_exists = machine_exists

    def _is_registered_machine(self, machine_id: str) -> bool:
        """Check the machine registry, unless a test checker is injected."""
        if self._machine_exists is not None:
            return self._machine_exists(machine_id)

        with get_session() as session:
            return get_machine(session, machine_id) is not None

    def run(
        self,
        query: str,
        top_k: int = DEFAULT_TOP_K,
        similarity_threshold: float = 0.0,
        max_context_characters: int = 12000,
        machine_id: str | None = None,
    ) -> RAGResult:
        """Run RAG, optionally restricting results to a registered machine."""
        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        if machine_id is not None:
            if not isinstance(machine_id, str) or not machine_id.strip():
                raise ValueError("machine_id cannot be empty.")

            machine_id = machine_id.strip()

            if not self._is_registered_machine(machine_id):
                raise ValueError(f"Unknown machine_id: {machine_id}")

            results = self.retriever.retrieve(
                query=query,
                top_k=top_k,
                similarity_threshold=similarity_threshold,
                machine_id=machine_id,
            )
        else:
            results = self.retriever.retrieve(
                query=query,
                top_k=top_k,
                similarity_threshold=similarity_threshold,
            )

        return RAGResult(
            query=query,
            context=build_context(
                results,
                max_characters=max_context_characters,
            ),
            sources=build_sources(results),
            retrieved_chunks=results,
            machine_id=machine_id,
        )
