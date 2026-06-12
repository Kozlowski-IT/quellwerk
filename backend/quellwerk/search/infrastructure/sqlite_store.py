"""SQLite chunk store + in-memory NumPy cosine index.

Implements the ingestion ChunkWriter port (write side) and the search
VectorIndex port (read side). Embeddings are normalized, so cosine
similarity reduces to a dot product over one small matrix — plenty fast
for corpora in the tens of thousands of chunks, with zero extra services.
"""
from __future__ import annotations

import sqlite3
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from ...ingestion.domain.models import Chunk
from ..domain.models import SearchHit

_SCHEMA = """
CREATE TABLE IF NOT EXISTS chunks (
  id INTEGER PRIMARY KEY,
  document TEXT NOT NULL,
  title TEXT NOT NULL,
  section TEXT NOT NULL,
  text TEXT NOT NULL,
  embedding BLOB NOT NULL
);
"""


class SqliteVectorStore:
    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.executescript(_SCHEMA)
        self._matrix: np.ndarray | None = None
        self._rows: list[tuple[str, str, str, str]] = []

    # ── ingestion.ChunkWriter ────────────────────────────────────────
    def replace_all(
        self, chunks: Sequence[Chunk], embeddings: Sequence[list[float]]
    ) -> int:
        with self._connect() as db:
            db.execute("DELETE FROM chunks")
            db.executemany(
                "INSERT INTO chunks (document, title, section, text, embedding)"
                " VALUES (?, ?, ?, ?, ?)",
                [
                    (
                        c.document,
                        c.title,
                        c.section,
                        c.text,
                        np.asarray(e, dtype=np.float32).tobytes(),
                    )
                    for c, e in zip(chunks, embeddings, strict=True)
                ],
            )
        self._matrix = None  # force reload on next search
        return len(chunks)

    # ── search.VectorIndex ───────────────────────────────────────────
    def top_k(self, embedding: list[float], k: int) -> list[SearchHit]:
        self._ensure_loaded()
        if self._matrix is None or len(self._rows) == 0:
            return []
        query = np.asarray(embedding, dtype=np.float32)
        scores = self._matrix @ query
        order = np.argsort(scores)[::-1][:k]
        return [
            SearchHit(
                document=self._rows[i][0],
                title=self._rows[i][1],
                section=self._rows[i][2],
                text=self._rows[i][3],
                score=float(scores[i]),
            )
            for i in order
        ]

    def documents(self) -> list[dict]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT document, title, COUNT(*) FROM chunks"
                " GROUP BY document, title ORDER BY title"
            ).fetchall()
        return [
            {"document": d, "title": t, "sections": n} for d, t, n in rows
        ]

    def _ensure_loaded(self) -> None:
        if self._matrix is not None:
            return
        with self._connect() as db:
            data = db.execute(
                "SELECT document, title, section, text, embedding FROM chunks"
            ).fetchall()
        if not data:
            return
        self._rows = [(d, t, s, x) for d, t, s, x, _ in data]
        self._matrix = np.stack(
            [np.frombuffer(e, dtype=np.float32) for *_, e in data]
        )

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self._db_path)
