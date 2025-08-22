import os
import chromadb
from typing import List, Dict, Any
from .base import VectorStore
from ..core.embeddings import embed_texts, embed_query
from ..core.settings import settings

class ChromaDB(VectorStore):
    def __init__(self, collection: str = "ragworks"):
        persist_dir = settings.CHROMA_DIR
        os.makedirs(persist_dir, exist_ok=True)
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.collection = self.client.get_or_create_collection(name=collection)

    def upsert(self, ids: List[str], documents: List[str], metadatas: List[Dict[str, Any]]):
        embs = embed_texts(documents)
        self.collection.upsert(ids=ids, documents=documents, metadatas=metadatas, embeddings=embs)

    def query(self, query_text: str, top_k: int = 5, filters: Dict[str, Any] | None = None):
        q = embed_query(query_text)
        res = self.collection.query(query_embeddings=[q], n_results=top_k, where=filters or {})
        out = []
        for i in range(len(res["ids"][0])):
            out.append({
                "id": res["ids"][0][i],
                "document": res["documents"][0][i],
                "metadata": res["metadatas"][0][i],
                "score": (res.get("distances") or [[None]])[0][i],
            })
        return out

    def reset(self):
        self.client.reset()
