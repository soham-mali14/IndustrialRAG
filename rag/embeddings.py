from functools import lru_cache
import numpy as np
from sentence_transformers import SentenceTransformer
from config.settings import EMBEDDING_MODEL

@lru_cache(maxsize=2)
def get_embedding_model(model_name=EMBEDDING_MODEL):
    return SentenceTransformer(model_name)

def embed_texts(texts, model_name=EMBEDDING_MODEL):
    texts = [str(x) for x in texts]
    if not texts:
        return np.empty((0, 0), dtype=np.float32)
    return np.asarray(get_embedding_model(model_name).encode(
        texts, convert_to_numpy=True, normalize_embeddings=True,
        show_progress_bar=False), dtype=np.float32)

def embed_query(query, model_name=EMBEDDING_MODEL):
    if not query or not query.strip():
        raise ValueError('Query cannot be empty.')
    return embed_texts([query], model_name)[0]
