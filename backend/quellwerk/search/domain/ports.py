"""Search ports."""
from typing import Protocol

from .models import SearchHit


class QueryEmbedder(Protocol):
    def embed_query(self, text: str) -> list[float]: ...


class VectorIndex(Protocol):
    def top_k(self, embedding: list[float], k: int) -> list[SearchHit]: ...
