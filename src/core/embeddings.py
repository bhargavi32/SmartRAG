from functools import lru_cache
from typing import List
from sentence_transformers import SentenceTransformer
from .settings import settings

@lru_cache(maxsize=1)
def _load_model():
    # MiniLM-L6-v2 outputs 384-dim cosine-normalized vectors
    return SentenceTransformer(settings.EMBEDDING_MODEL)

def embed_texts(texts: List[str]) -> list[list[float]]:
    model = _load_model()
    return model.encode(texts, normalize_embeddings=True).tolist()

def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]
