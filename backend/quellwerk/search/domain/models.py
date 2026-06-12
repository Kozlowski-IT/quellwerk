"""Search domain models — framework-free."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class SearchHit:
    document: str
    title: str
    section: str
    text: str
    score: float  # cosine similarity, 0..1


@dataclass(frozen=True)
class Answer:
    text: str
    source_indexes: list[int]  # which hits the answer is based on (0-based)


@dataclass(frozen=True)
class SearchResult:
    query: str
    hits: list[SearchHit] = field(default_factory=list)
    answer: Answer | None = None  # None while no generator is configured
