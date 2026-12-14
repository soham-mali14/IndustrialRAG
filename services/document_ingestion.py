"""Validate, chunk and add a document to the persistent FAISS index."""
from dataclasses import asdict
from pathlib import Path
from rag.document_processor import process_document
from rag.vector_store import FAISSVectorStore
from config.settings import FAISS_DIR
from database.repository import create_document
from database.models import Document

def index_document(path, session, *, machine_id=None):
    source_path=Path(path)
    processed=process_document(source_path,machine_id=machine_id)
    if session.query(Document).filter_by(document_name=processed.document_name).first():
        raise ValueError(f"A document named '{processed.document_name}' is already registered. Rename it before uploading again.")
    store=FAISSVectorStore()
    existing=[]
    if store.index_path.exists() and store.metadata_path.exists():
        store.load()
        existing=[asdict(item) for item in store.metadata]
    new_chunks=[asdict(item) for item in processed.chunks]
    if not new_chunks:
        raise ValueError("The document did not produce any searchable chunks.")
    # Rebuild in one pass so old and new vectors share the same embedding space.
    store.build(existing+new_chunks)
    store.save()
    create_document(session,document_name=processed.document_name,
        document_type=processed.document_type,pages=len(processed.pages),
        chunks=len(processed.chunks),status="INDEXED")
    return processed
