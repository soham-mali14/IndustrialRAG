from rag.context_builder import build_context, build_sources, format_source_label
from rag.pipeline import RAGPipeline
import pytest


def sample_results():
    return [
        {
            "chunk_id": "chunk-1",
            "document_name": "Machine_Manual.pdf",
            "page_number": 4,
            "section": "Lubrication",
            "document_type": "pdf",
            "machine_id": "CNC-001",
            "text": "Check the lubrication level before operation.",
            "similarity": 0.91,
        },
        {
            "chunk_id": "chunk-2",
            "document_name": "Machine_Manual.pdf",
            "page_number": 5,
            "section": "Maintenance",
            "document_type": "pdf",
            "machine_id": "CNC-001",
            "text": "Replace the filter according to the maintenance schedule.",
            "similarity": 0.84,
        },
    ]


def test_format_source_label():
    label = format_source_label(sample_results()[0])

    assert "Machine_Manual.pdf" in label
    assert "page 4" in label
    assert "section Lubrication" in label
    assert "machine CNC-001" in label


def test_build_context():
    context = build_context(sample_results())

    assert "Check the lubrication level" in context
    assert "Replace the filter" in context
    assert "Machine_Manual.pdf" in context


def test_build_context_respects_character_limit():
    context = build_context(sample_results(), max_characters=60)

    assert len(context) <= 60


def test_build_sources():
    sources = build_sources(sample_results())

    assert len(sources) == 2
    assert sources[0]["rank"] == 1
    assert sources[0]["page_number"] == 4
    assert sources[1]["chunk_id"] == "chunk-2"


class FakeRetriever:
    def retrieve(self, query, top_k=5, similarity_threshold=0.0):
        assert query == "How do I maintain the machine?"
        return sample_results()


def test_rag_pipeline():
    pipeline = RAGPipeline(retriever=FakeRetriever())

    result = pipeline.run("How do I maintain the machine?")

    assert result.query == "How do I maintain the machine?"
    assert len(result.retrieved_chunks) == 2
    assert len(result.sources) == 2
    assert "lubrication" in result.context.lower()


def test_rag_pipeline_rejects_empty_query():
    pipeline = RAGPipeline(retriever=FakeRetriever())

    with pytest.raises(ValueError, match="Query cannot be empty"):
        pipeline.run("   ")
