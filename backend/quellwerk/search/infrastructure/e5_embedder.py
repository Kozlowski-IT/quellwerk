"""Local sentence-transformer embedder (CPU, no external services).

multilingual-e5 expects 'query: ' / 'passage: ' prefixes — that asymmetry
is exactly what makes question→passage retrieval work well.
"""
from collections.abc import Sequence

from sentence_transformers import SentenceTransformer


class E5Embedder:
    def __init__(self, model_name: str) -> None:
        self._model = SentenceTransformer(model_name, device="cpu")

    def embed_query(self, text: str) -> list[float]:
        return self._model.encode(
            [f"query: {text}"], normalize_embeddings=True
        )[0].tolist()

    def embed_passages(self, texts: Sequence[str]) -> list[list[float]]:
        vectors = self._model.encode(
            [f"passage: {t}" for t in texts],
            normalize_embeddings=True,
            batch_size=16,
            show_progress_bar=False,
        )
        return [v.tolist() for v in vectors]
