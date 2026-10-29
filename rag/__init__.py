"""RAG package exports."""

from .context_builder import build_context, build_sources, format_source_label
from .citations import SourceCitation, build_citations, format_citations
from .answer_formatter import append_source_section, validate_citation_ids
from .generator import GeneratedAnswer, RAGGenerator
from .llm import LLMError, LLMResponse, MockLLM, OllamaLLM
from .pipeline import RAGPipeline, RAGResult
from .prompt_builder import build_prompt

__all__ = [
    "build_context",
    "build_sources",
    "format_source_label",
    "SourceCitation", "build_citations", "format_citations",
    "append_source_section", "validate_citation_ids",
    "GeneratedAnswer",
    "RAGGenerator",
    "LLMError",
    "LLMResponse",
    "MockLLM",
    "OllamaLLM",
    "RAGPipeline",
    "RAGResult",
    "build_prompt",
]
