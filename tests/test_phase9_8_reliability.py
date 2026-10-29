import json

import pytest

from rag.vector_store import FAISSVectorStore


def test_missing_index_file_raises_clear_error(tmp_path):
    store = FAISSVectorStore(
        index_path=tmp_path / "missing.index",
        metadata_path=tmp_path / "metadata.json",
    )

    with pytest.raises(FileNotFoundError, match="FAISS index not found"):
        store.load()


def test_missing_metadata_file_raises_clear_error(tmp_path):
    index_path = tmp_path / "index.faiss"
    index_path.write_bytes(b"placeholder")

    store = FAISSVectorStore(
        index_path=index_path,
        metadata_path=tmp_path / "missing.json",
    )

    with pytest.raises(FileNotFoundError, match="FAISS metadata not found"):
        store.load()


def test_corrupted_metadata_json_raises_clear_error(tmp_path, monkeypatch):
    import rag.vector_store as vector_store_module

    index_path = tmp_path / "index.faiss"
    metadata_path = tmp_path / "metadata.json"

    index_path.write_bytes(b"placeholder")
    metadata_path.write_text("{invalid json", encoding="utf-8")

    class FakeIndex:
        ntotal = 1

    monkeypatch.setattr(
        vector_store_module.faiss,
        "read_index",
        lambda path: FakeIndex(),
    )

    store = FAISSVectorStore(index_path=index_path, metadata_path=metadata_path)

    with pytest.raises(json.JSONDecodeError):
        store.load()


def test_index_metadata_count_mismatch_is_rejected(tmp_path, monkeypatch):
    import rag.vector_store as vector_store_module

    index_path = tmp_path / "index.faiss"
    metadata_path = tmp_path / "metadata.json"

    index_path.write_bytes(b"placeholder")
    metadata_path.write_text("[]", encoding="utf-8")

    class FakeIndex:
        ntotal = 2

    monkeypatch.setattr(
        vector_store_module.faiss,
        "read_index",
        lambda path: FakeIndex(),
    )

    store = FAISSVectorStore(index_path=index_path, metadata_path=metadata_path)

    with pytest.raises(
        ValueError,
        match="FAISS index and metadata count do not match",
    ):
        store.load()


def test_search_rejects_top_k_zero():
    from rag.vector_store import FAISSVectorStore

    store = FAISSVectorStore()

    class FakeIndex:
        ntotal = 1

    store.index = FakeIndex()

    with pytest.raises(ValueError, match="top_k must be at least 1"):
        store.search("test query", top_k=0)


def test_search_rejects_blank_query():
    from rag.vector_store import FAISSVectorStore

    store = FAISSVectorStore()

    class FakeIndex:
        ntotal = 1

    store.index = FakeIndex()

    with pytest.raises(ValueError, match="Query cannot be empty"):
        store.search("   ")


def test_search_rejects_blank_machine_id():
    from rag.vector_store import FAISSVectorStore

    store = FAISSVectorStore()

    class FakeIndex:
        ntotal = 1

    store.index = FakeIndex()

    with pytest.raises(ValueError, match="machine_id cannot be empty"):
        store.search("test query", machine_id="   ")
