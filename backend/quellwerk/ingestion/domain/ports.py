"""Ingestion ports — implemented by infrastructure adapters."""
from collections.abc import Sequence
from typing import Protocol

from .models import Chunk, RawDocument


class DocumentSource(Protocol):
    def load(self) -> list[RawDocument]: ...


class PassageEmbedder(Protocol):
    def embed_passages(self, texts: Sequence[str]) -> list[list[float]]: ...


class ChunkWriter(Protocol):
    def replace_all(
        self, chunks: Sequence[Chunk], embeddings: Sequence[list[float]]
    ) -> int: ...
