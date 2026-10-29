
import pytest

from rag.pipeline import RAGPipeline


class FakeRetriever:
    def __init__(self):
        self.calls = []

    def retrieve(self, query, top_k=5, similarity_threshold=0.0,
                 machine_id=None):
        self.calls.append({
            "query": query,
            "machine_id": machine_id,
        })
        return []


def test_registered_machine_is_accepted():
    retriever = FakeRetriever()
    pipeline = RAGPipeline(
        retriever=retriever,
        machine_exists=lambda machine_id: machine_id in {"M001", "M002"},
    )

    result = pipeline.run("Check motor temperature", machine_id="M001")

    assert result.machine_id == "M001"
    assert retriever.calls[0]["machine_id"] == "M001"


def test_unknown_machine_is_rejected():
    retriever = FakeRetriever()
    pipeline = RAGPipeline(
        retriever=retriever,
        machine_exists=lambda machine_id: machine_id in {"M001", "M002"},
    )

    with pytest.raises(ValueError, match="Unknown machine_id: UNKNOWN"):
        pipeline.run("Check temperature", machine_id="UNKNOWN")

    assert retriever.calls == []


def test_machine_id_is_trimmed():
    retriever = FakeRetriever()
    pipeline = RAGPipeline(
        retriever=retriever,
        machine_exists=lambda machine_id: machine_id == "M001",
    )

    result = pipeline.run("Check temperature", machine_id=" M001 ")

    assert result.machine_id == "M001"
    assert retriever.calls[0]["machine_id"] == "M001"


def test_unfiltered_query_preserves_legacy_behavior():
    retriever = FakeRetriever()
    pipeline = RAGPipeline(
        retriever=retriever,
        machine_exists=lambda machine_id: False,
    )

    result = pipeline.run("General industrial troubleshooting")

    assert result.machine_id is None
    assert retriever.calls[0]["machine_id"] is None


def test_blank_machine_id_is_rejected():
    pipeline = RAGPipeline(
        retriever=FakeRetriever(),
        machine_exists=lambda machine_id: True,
    )

    with pytest.raises(ValueError, match="machine_id cannot be empty"):
        pipeline.run("Check temperature", machine_id=" ")
