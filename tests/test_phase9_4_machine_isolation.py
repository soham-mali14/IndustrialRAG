import numpy as np
import pytest

from rag.pipeline import RAGPipeline
from rag.vector_store import FAISSVectorStore, VectorMetadata


class FakeIndex:
    """Small fake FAISS index for isolated unit tests."""

    def __init__(self):
        self.ntotal = 2

    def search(self, query, k):
        scores = np.array([[0.90, 0.80]], dtype=np.float32)
        ids = np.array([[0, 1]], dtype=np.int64)
        return scores[:, :k], ids[:, :k]


def make_store():
    """Create a test vector store without loading real models or files."""

    store = FAISSVectorStore()
    store.index = FakeIndex()

    store.metadata = [
        VectorMetadata(
            chunk_id="M001-chunk-1",
            document_name="M001_manual.txt",
            page_number=1,
            section="Troubleshooting",
            document_type="txt",
            machine_id="M001",
            text="Industrial motor overheating causes.",
        ),
        VectorMetadata(
            chunk_id="M002-chunk-1",
            document_name="M002_manual.txt",
            page_number=1,
            section="Troubleshooting",
            document_type="txt",
            machine_id="M002",
            text="Industrial pump overheating causes.",
        ),
    ]

    return store


@pytest.fixture
def configured_store(monkeypatch):
    monkeypatch.setattr(
        "rag.vector_store.embed_query",
        lambda query: np.array([1.0, 0.0], dtype=np.float32),
    )
    return make_store()


@pytest.mark.parametrize("machine_id", ["M001", "M002"])
def test_machine_filter_returns_only_requested_machine(
    configured_store, machine_id
):
    results = configured_store.search(
        query="What causes overheating?",
        top_k=5,
        machine_id=machine_id,
    )

    assert results
    assert all(item["machine_id"] == machine_id for item in results)


def test_unknown_machine_returns_no_sources(configured_store):
    results = configured_store.search(
        query="What causes overheating?",
        top_k=5,
        machine_id="UNKNOWN",
    )

    assert results == []


def test_empty_machine_id_is_rejected_by_vector_store(configured_store):
    with pytest.raises(ValueError):
        configured_store.search(
            query="What causes overheating?",
            top_k=5,
            machine_id=" ",
        )


def test_empty_machine_id_is_rejected_by_pipeline():
    pipeline = RAGPipeline()

    with pytest.raises(ValueError):
        pipeline.run(
            "What causes overheating?",
            machine_id=" ",
        )


def test_search_without_machine_filter_preserves_legacy_behavior(
    configured_store,
):
    results = configured_store.search(
        query="What causes overheating?",
        top_k=5,
    )

    assert len(results) == 2
