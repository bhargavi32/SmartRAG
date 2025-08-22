from abc import ABC, abstractmethod
from typing import List, Dict, Any

class VectorStore(ABC):
    @abstractmethod
    def upsert(self, ids: List[str], documents: List[str], metadatas: List[Dict[str, Any]]):
        ...

    @abstractmethod
    def query(self, query_text: str, top_k: int = 5, filters: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
        ...

    @abstractmethod
    def reset(self):
        ...
