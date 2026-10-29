from pathlib import Path
from rag.vector_store import FAISSVectorStore

def index_chunks(chunks, index_path: Path | None = None, metadata_path: Path | None = None):
    store=FAISSVectorStore(index_path, metadata_path)
    store.build(list(chunks)); store.save(); return store
