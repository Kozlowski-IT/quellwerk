"""Source-only mode: the UI shows ranked passages, no generated answer.

This keeps the public demo at zero running cost. Configure an API key
(see anthropic_generator.py) to enable generated answers.
"""
from ...search.domain.models import Answer, SearchHit


class NullAnswerGenerator:
    def generate(self, query: str, hits: list[SearchHit]) -> Answer | None:
        return None
