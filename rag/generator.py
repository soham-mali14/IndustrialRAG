from __future__ import annotations
from config.settings import DEFAULT_TOP_K
from dataclasses import dataclass
from typing import Optional

from .answer_formatter import append_source_section
from .citations import SourceCitation, build_citations
from .llm import LLMResponse, OllamaLLM
from .pipeline import RAGPipeline
from .prompt_builder import build_prompt


@dataclass
class GeneratedAnswer:
    query: str
    answer: str
    cited_answer: str
    sources: list[str]
    citations: list[SourceCitation]
    retrieved_chunks: list[dict]
    model: str = "unknown"
    provider: str = "unknown"


class RAGGenerator:
    def __init__(self, pipeline: RAGPipeline, llm: Optional[object] = None) -> None:
        self.pipeline = pipeline
        self.llm = llm or OllamaLLM()

    
    def generate(
        self,
        query: str,
        top_k: Optional[int] = None,
        similarity_threshold: float = 0.0,
        max_context_characters: int = 12000,
    ) -> GeneratedAnswer:
        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        effective_top_k = DEFAULT_TOP_K if top_k is None else top_k

        if (
            isinstance(effective_top_k, bool)
            or not isinstance(effective_top_k, int)
            or effective_top_k < 1
        ):
            raise ValueError("top_k must be an integer of at least 1.")

        result = self.pipeline.run(
            query=query,
            top_k=effective_top_k,
            similarity_threshold=similarity_threshold,
            max_context_characters=max_context_characters,
        )

        citations = build_citations(result.retrieved_chunks)
        prompt = build_prompt(
            query=result.query,
            context=result.context,
            sources=[citation.label() for citation in citations],
        )
        response: LLMResponse = self.llm.generate(prompt)
        raw_answer = response.text.strip()

        return GeneratedAnswer(
            query=result.query,
            answer=raw_answer,
            cited_answer=append_source_section(raw_answer, citations),
            sources=[citation.label() for citation in citations],
            citations=citations,
            retrieved_chunks=result.retrieved_chunks,
            model=response.model,
            provider=response.provider,
        )

