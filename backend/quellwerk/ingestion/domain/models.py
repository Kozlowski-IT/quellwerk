"""Ingestion domain models — framework-free."""
from dataclasses import dataclass


@dataclass(frozen=True)
class RawDocument:
    """A source document as loaded from disk, before chunking."""

    name: str  # file stem, e.g. "urlaubsregelung"
    title: str  # human title from the first heading
    text: str  # full markdown body


@dataclass(frozen=True)
class Chunk:
    """A searchable passage: one document section (or part of it)."""

    document: str
    title: str
    section: str
    text: str
