"""Optional LLM answers via the Claude API — only active when configured.

Guard rails for a public demo:
- enabled only if QUELLWERK_ANTHROPIC_KEY is set
- hard daily budget (request count), resets at midnight; over budget →
  falls back to source-only mode instead of failing
- answers are short and strictly grounded in the retrieved passages
"""
from __future__ import annotations

import datetime as _dt
import json
import urllib.request

from ...search.domain.models import Answer, SearchHit

_MODEL = "claude-haiku-4-5-20251001"
_MAX_TOKENS = 400


class AnthropicAnswerGenerator:
    def __init__(self, api_key: str, daily_request_budget: int = 200) -> None:
        self._api_key = api_key
        self._budget = daily_request_budget
        self._day = _dt.date.today()
        self._used = 0

    def generate(self, query: str, hits: list[SearchHit]) -> Answer | None:
        if not self._take_budget():
            return None
        sources = "\n\n".join(
            f"[Quelle {i + 1}: {h.title} – {h.section}]\n{h.text}"
            for i, h in enumerate(hits)
        )
        prompt = (
            "Beantworte die Frage ausschließlich anhand der Quellen. "
            "Antworte kurz auf Deutsch und nenne die benutzten Quellen als [Quelle N]. "
            f"Wenn die Quellen keine Antwort hergeben, sage das.\n\n{sources}\n\nFrage: {query}"
        )
        body = json.dumps(
            {
                "model": _MODEL,
                "max_tokens": _MAX_TOKENS,
                "messages": [{"role": "user", "content": prompt}],
            }
        ).encode()
        request = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=body,
            headers={
                "x-api-key": self._api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                payload = json.load(response)
            text = "".join(
                block["text"] for block in payload["content"] if block["type"] == "text"
            )
        except Exception:
            return None  # degrade to source-only rather than break the demo
        used = [
            i for i in range(len(hits)) if f"[Quelle {i + 1}]" in text
        ] or list(range(len(hits)))
        return Answer(text=text, source_indexes=used)

    def _take_budget(self) -> bool:
        today = _dt.date.today()
        if today != self._day:
            self._day, self._used = today, 0
        if self._used >= self._budget:
            return False
        self._used += 1
        return True
