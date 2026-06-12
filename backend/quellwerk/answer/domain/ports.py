"""Answer port — the pluggable LLM step. Demo default: no LLM, no cost."""
from typing import Protocol

from ...search.domain.models import Answer, SearchHit


class AnswerGenerator(Protocol):
    def generate(self, query: str, hits: list[SearchHit]) -> Answer | None: ...
