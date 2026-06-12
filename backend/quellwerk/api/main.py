"""FastAPI adapter — wires the contexts together and exposes REST."""
from __future__ import annotations

import time
from collections import defaultdict, deque

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from ..answer.infrastructure.anthropic_generator import AnthropicAnswerGenerator
from ..answer.infrastructure.null_generator import NullAnswerGenerator
from ..ingestion.application.ingest_service import IngestService
from ..ingestion.infrastructure.markdown_source import MarkdownDirectorySource
from ..search.application.search_service import SearchService
from ..search.infrastructure.e5_embedder import E5Embedder
from ..search.infrastructure.sqlite_store import SqliteVectorStore
from ..shared import config

app = FastAPI(title="Quellwerk", docs_url="/api/docs", openapi_url="/api/openapi.json")

_store = SqliteVectorStore(config.DB_PATH)
_embedder = E5Embedder(config.MODEL_NAME)
_answers = (
    AnthropicAnswerGenerator(config.ANTHROPIC_KEY, config.DAILY_ANSWER_BUDGET)
    if config.ANTHROPIC_KEY
    else NullAnswerGenerator()
)
_search = SearchService(_embedder, _store, _answers)

# simple per-IP sliding-window rate limit — enough for a public demo
_requests: dict[str, deque[float]] = defaultdict(deque)


def _rate_limit(request: Request) -> None:
    ip = request.client.host if request.client else "unknown"
    window = _requests[ip]
    now = time.monotonic()
    while window and now - window[0] > 60:
        window.popleft()
    if len(window) >= config.RATE_LIMIT_PER_MINUTE:
        raise HTTPException(status_code=429, detail="Zu viele Anfragen, bitte kurz warten.")
    window.append(now)


class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=300)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "answers_enabled": not isinstance(_answers, NullAnswerGenerator)}


@app.get("/api/documents")
def documents() -> list[dict]:
    return _store.documents()


@app.post("/api/search")
def search(body: SearchRequest, request: Request) -> dict:
    _rate_limit(request)
    result = _search.search(body.query)
    return {
        "query": result.query,
        "hits": [vars(h) for h in result.hits],
        "answer": vars(result.answer) if result.answer else None,
    }


def ingest() -> int:
    """CLI entry: (re)build the index from the corpus directory."""
    service = IngestService(
        MarkdownDirectorySource(config.CORPUS_DIR), _embedder, _store
    )
    return service.run()


if __name__ == "__main__":
    print(f"ingested {ingest()} chunks from {config.CORPUS_DIR}")
