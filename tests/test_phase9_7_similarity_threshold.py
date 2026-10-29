import numpy as np
import pytest

from rag.vector_store import FAISSVectorStore, VectorMetadata


class FakeIndex:
    ntotal = 3

    def search(self, query, k):
        scores = np.array([[0.95, 0.60, 0.20]], dtype=np.float32)
        ids = np.array([[0, 1, 2]], dtype=np.int64)
        return scores[:, :k], ids[:, :k]


@pytest.fixture
def store():
    vector_store = FAISSVectorStore()
    vector_store.index = FakeIndex()
    vector_store.metadata = [
        VectorMetadata(
            chunk_id="chunk-1",
            document_name="M001_manual.txt",
            page_number=1,
            section="Maintenance",
            document_type="manual",
            machine_id="M001",
            text="High similarity result",
        ),
        VectorMetadata(
            chunk_id="chunk-2",
            document_name="M001_manual.txt",
            page_number=2,
            section="Troubleshooting",
            document_type="manual",
            machine_id="M001",
            text="Medium similarity result",
        ),
        VectorMetadata(
            chunk_id="chunk-3",
            document_name="M002_manual.txt",
            page_number=1,
            section="Overview",
            document_type="manual",
            machine_id="M002",
            text="Low similarity result",
        ),
    ]
    return vector_store


def test_threshold_filters_low_similarity_results(store, monkeypatch):
    monkeypatch.setattr(
        "rag.vector_store.embed_query",
        lambda query: np.array([1.0, 0.0], dtype=np.float32),
    )

    results = store.search("test query", similarity_threshold=0.70)

    assert len(results) == 1
    assert results[0]["chunk_id"] == "chunk-1"
    assert results[0]["similarity"] == pytest.approx(0.95)


def test_score_equal_to_threshold_is_included(store, monkeypatch):
    monkeypatch.setattr(
        "rag.vector_store.embed_query",
        lambda query: np.array([1.0, 0.0], dtype=np.float32),
    )

    results = store.search("test query", similarity_threshold=0.60)

    assert [item["chunk_id"] for item in results] == ["chunk-1", "chunk-2"]


def test_threshold_above_all_scores_returns_empty_results(store, monkeypatch):
    monkeypatch.setattr(
        "rag.vector_store.embed_query",
        lambda query: np.array([1.0, 0.0], dtype=np.float32),
    )

    results = store.search("test query", similarity_threshold=0.99)

    assert results == []


def test_threshold_respects_top_k_after_filtering(store, monkeypatch):
    monkeypatch.setattr(
        "rag.vector_store.embed_query",
        lambda query: np.array([1.0, 0.0], dtype=np.float32),
    )

    results = store.search(
        "test query",
        top_k=1,
        similarity_threshold=0.10,
    )

    assert len(results) == 1
    assert results[0]["chunk_id"] == "chunk-1"


def test_threshold_and_machine_filter_work_together(store, monkeypatch):
    monkeypatch.setattr(
        "rag.vector_store.embed_query",
        lambda query: np.array([1.0, 0.0], dtype=np.float32),
    )

    results = store.search(
        "test query",
        similarity_threshold=0.50,
        machine_id="M001",
    )

    assert [item["chunk_id"] for item in results] == ["chunk-1", "chunk-2"]
    assert all(item["machine_id"] == "M001" for item in results)
