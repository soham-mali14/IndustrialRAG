import numpy as np
import pytest
from rag.vector_store import FAISSVectorStore, VectorMetadata

def test_metadata():
    x=VectorMetadata('c1','m.pdf',2,'Safety','pdf','CNC-001','text')
    assert x.page_number == 2 and x.machine_id == 'CNC-001'

def test_empty_build():
    with pytest.raises(ValueError): FAISSVectorStore().build([])

def test_empty_text():
    with pytest.raises(ValueError): FAISSVectorStore().build([{'text':' '}])

def test_search_without_index():
    with pytest.raises(RuntimeError): FAISSVectorStore().search('test')

def test_embedding_contract(monkeypatch):
    from rag import embeddings
    class Fake:
        def encode(self, texts, **kwargs):
            assert kwargs['normalize_embeddings'] is True
            return np.array([[1,0],[0,1]], dtype=np.float32)
    monkeypatch.setattr(embeddings, 'get_embedding_model', lambda model_name=embeddings.EMBEDDING_MODEL: Fake())
    x=embeddings.embed_texts(['a','b']); assert x.shape==(2,2) and x.dtype==np.float32
