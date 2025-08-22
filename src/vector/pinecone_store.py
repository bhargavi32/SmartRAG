from typing import List, Dict, Any
from pinecone import Pinecone, ServerlessSpec
from ..core.settings import settings
from ..core.embeddings import embed_texts, embed_query
from .base import VectorStore

class PineconeDB(VectorStore):
    def __init__(self, index_name: str | None = None):
        self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        self.index_name = index_name or settings.PINECONE_INDEX_NAME
        # Create serverless index if it doesn't exist
        existing = [i["name"] for i in self.pc.list_indexes()]
        if self.index_name not in existing:
            # MiniLM-L6-v2 dimension = 384
            self.pc.create_index(
                name=self.index_name,
                dimension=384,
                metric="cosine",
                spec=ServerlessSpec(cloud=settings.PINECONE_CLOUD, region=settings.PINECONE_REGION),
            )
        self.index = self.pc.Index(self.index_name)

    def upsert(self, ids: List[str], documents: List[str], metadatas: List[Dict[str, Any]]):
        vectors = embed_texts(documents)
        payload = [
            {"id": ids[i], "values": vectors[i], "metadata": {**(metadatas[i] or {}), "text": documents[i]}}
            for i in range(len(ids))
        ]
        self.index.upsert(vectors=payload)

    def query(self, query_text: str, top_k: int = 5, filters: Dict[str, Any] | None = None):
        q = embed_query(query_text)
        res = self.index.query(vector=q, top_k=top_k, include_metadata=True, filter=filters or {})
        out = []
        for m in res.get("matches", []):
            out.append({
                "id": m.get("id"),
                "document": (m.get("metadata") or {}).get("text", ""),
                "metadata": m.get("metadata"),
                "score": m.get("score"),
            })
        return out

    def reset(self):
        self.index.delete(delete_all=True)
