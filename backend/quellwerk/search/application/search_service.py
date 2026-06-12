"""Use case: answer a natural-language query with sourced passages."""
from ...answer.domain.ports import AnswerGenerator
from ..domain.models import SearchResult
from ..domain.ports import QueryEmbedder, VectorIndex

MIN_SCORE = 0.78  # below this, e5 hits are noise for short German queries
DEFAULT_K = 5


class SearchService:
    def __init__(
        self,
        embedder: QueryEmbedder,
        index: VectorIndex,
        answer_generator: AnswerGenerator,
    ) -> None:
        self._embedder = embedder
        self._index = index
        self._answers = answer_generator

    def search(self, query: str, k: int = DEFAULT_K) -> SearchResult:
        query = query.strip()
        if not query:
            return SearchResult(query=query)
        embedding = self._embedder.embed_query(query)
        hits = [h for h in self._index.top_k(embedding, k) if h.score >= MIN_SCORE]
        answer = self._answers.generate(query, hits) if hits else None
        return SearchResult(query=query, hits=hits, answer=answer)
