import json
from dataclasses import dataclass, asdict
from pathlib import Path
import faiss
from typing import Any
from config.settings import FAISS_DIR
from rag.embeddings import embed_texts, embed_query

@dataclass
class VectorMetadata:
    chunk_id: str
    document_name: str
    page_number: int | None
    section: str | None
    document_type: str
    machine_id: str | None
    text: str

class FAISSVectorStore:
    def __init__(self, index_path=None, metadata_path=None):
        self.index_path = Path(index_path or FAISS_DIR / 'industrialrag.index')
        self.metadata_path = Path(metadata_path or FAISS_DIR / 'industrialrag_metadata.json')
        self.index = None
        self.metadata = []

    @property
    def is_ready(self):
        return self.index is not None and self.index.ntotal > 0

    def build(self, chunks):
        chunks = list(chunks)
        if not chunks: raise ValueError('Cannot build a vector store from zero chunks.')
        texts = [str(c.get('text','')) for c in chunks]
        if any(not t.strip() for t in texts): raise ValueError('All chunks must contain non-empty text.')
        vectors = embed_texts(texts)
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)
        self.metadata = [VectorMetadata(
            str(c.get('chunk_id', f'chunk-{i}')), str(c.get('document_name','')),
            self._int(c.get('page_number')), self._str(c.get('section')),
            str(c.get('document_type','')), self._str(c.get('machine_id')), texts[i]
        ) for i,c in enumerate(chunks)]

   
    def search( self, query, top_k=5, similarity_threshold=0.0, machine_id=None, ):
        """Search relevant chunks, optionally filtering by machine ID."""
        if not self.is_ready:
            raise RuntimeError('FAISS index is not built.')

        if not query or not query.strip():
            raise ValueError('Query cannot be empty.')

        if top_k < 1:
            raise ValueError('top_k must be at least 1.')

        if machine_id is not None and not str(machine_id).strip():
            raise ValueError('machine_id cannot be empty.')

        # Search all indexed chunks when filtering by machine,
        # so matching chunks are not missed due to ranking.
        search_k = (
            self.index.ntotal
            if machine_id is not None
            else min(top_k, self.index.ntotal)
        )

        scores, ids = self.index.search( embed_query(query).reshape(1, -1), search_k,
        )

        results = []

        for score, idx in zip(scores[0], ids[0]):
            if idx < 0:
                continue

            metadata = self.metadata[int(idx)]

            if (
                machine_id is not None
                and metadata.machine_id != str(machine_id).strip()
            ):
                continue

            if float(score) < similarity_threshold:
                continue

            item = asdict(metadata)
            item['similarity'] = float(score)
            results.append(item)

            if len(results) >= top_k:
                break

        return results


    def save(self):
        if self.index is None: raise RuntimeError('Cannot save an unbuilt FAISS index.')
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(self.index_path))
        self.metadata_path.write_text(json.dumps([asdict(x) for x in self.metadata], indent=2, ensure_ascii=False), encoding='utf-8')

    def load(self):
        if not self.index_path.exists(): raise FileNotFoundError(f'FAISS index not found: {self.index_path}')
        if not self.metadata_path.exists(): raise FileNotFoundError(f'FAISS metadata not found: {self.metadata_path}')
        self.index=faiss.read_index(str(self.index_path))
        self.metadata=[VectorMetadata(**x) for x in json.loads(self.metadata_path.read_text(encoding='utf-8'))]
        if self.index.ntotal != len(self.metadata): raise ValueError('FAISS index and metadata count do not match.')

    @staticmethod
    def _str(v): return None if v is None or not str(v).strip() else str(v)
    @staticmethod
    def _int(v): return None if v is None or v == '' else int(v)
