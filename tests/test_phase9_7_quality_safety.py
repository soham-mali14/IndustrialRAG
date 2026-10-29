from unittest.mock import Mock

import pytest

from rag.pipeline import RAGPipeline


class FakeRetriever:
    def __init__(self, results=None):
        self.results = results if results is not None else []
        self.last_kwargs = None

    def retrieve(self, **kwargs):
        self.last_kwargs = kwargs
        return self.results


def make_chunk(
    text="Motor overheating may be caused by blocked ventilation.",
    machine_id="M001",
    document_name="M001_manual.txt",
    page_number=1,
    score=0.9,
):
    return {
        "text": text,
        "machine_id": machine_id,
        "document_name": document_name,
        "page_number": page_number,
        "similarity": score,
        "chunk_id": "M001_manual-00001",
        "section": "Troubleshooting",
        "document_type": "manual",
    }


def test_empty_retrieval_returns_empty_context_and_sources():
    pipeline = RAGPipeline(retriever=FakeRetriever([]))
    result = pipeline.run("What causes overheating?")

    assert result.context == ""
    assert result.sources == []
    assert result.retrieved_chunks == []


def test_retrieved_context_contains_relevant_text():
    pipeline = RAGPipeline(retriever=FakeRetriever([make_chunk()]))
    result = pipeline.run("What causes overheating?")

    assert "blocked ventilation" in result.context


def test_sources_preserve_document_attribution():
    pipeline = RAGPipeline(
        retriever=FakeRetriever([make_chunk()])
    )
    result = pipeline.run("What causes overheating?")

    assert result.sources
    source_text = str(result.sources)
    assert "M001_manual.txt" in source_text
    assert "1" in source_text


def test_machine_filter_is_forwarded_to_retriever():
    retriever = FakeRetriever([make_chunk()])
    pipeline = RAGPipeline(
        retriever=retriever,
        machine_exists=lambda machine_id: machine_id == "M001",
    )

    pipeline.run("What causes overheating?", machine_id="M001")

    assert retriever.last_kwargs["machine_id"] == "M001"


def test_unknown_machine_is_rejected_before_retrieval():
    retriever = FakeRetriever([])
    pipeline = RAGPipeline(
        retriever=retriever,
        machine_exists=lambda machine_id: machine_id == "M001",
    )

    with pytest.raises(ValueError, match="Unknown machine_id"):
        pipeline.run("What causes overheating?", machine_id="M999")

    assert retriever.last_kwargs is None


def test_blank_query_is_rejected():
    pipeline = RAGPipeline(retriever=FakeRetriever([]))

    with pytest.raises(ValueError, match="Query cannot be empty"):
        pipeline.run("   ")


def test_blank_machine_id_is_rejected():
    pipeline = RAGPipeline(
        retriever=FakeRetriever([]),
        machine_exists=lambda machine_id: True,
    )

    with pytest.raises(ValueError, match="machine_id cannot be empty"):
        pipeline.run("What causes overheating?", machine_id="   ")
