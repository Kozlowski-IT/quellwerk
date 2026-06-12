from quellwerk.answer.infrastructure.null_generator import NullAnswerGenerator
from quellwerk.search.application.search_service import MIN_SCORE, SearchService
from quellwerk.search.domain.models import Answer, SearchHit


def hit(score: float, text: str = "passage") -> SearchHit:
    return SearchHit(document="d", title="T", section="S", text=text, score=score)


class FakeEmbedder:
    def embed_query(self, text: str) -> list[float]:
        return [1.0, 0.0]


class FakeIndex:
    def __init__(self, hits: list[SearchHit]) -> None:
        self._hits = hits

    def top_k(self, embedding: list[float], k: int) -> list[SearchHit]:
        return self._hits[:k]


class RecordingGenerator:
    def __init__(self) -> None:
        self.calls = 0

    def generate(self, query: str, hits: list[SearchHit]) -> Answer | None:
        self.calls += 1
        return Answer(text="antwort", source_indexes=[0])


def test_filters_low_score_noise():
    index = FakeIndex([hit(0.95), hit(MIN_SCORE - 0.05)])
    service = SearchService(FakeEmbedder(), index, NullAnswerGenerator())
    result = service.search("Wie viele Urlaubstage?")
    assert len(result.hits) == 1
    assert result.hits[0].score == 0.95


def test_empty_query_returns_empty_result_without_embedding():
    service = SearchService(FakeEmbedder(), FakeIndex([hit(0.9)]), NullAnswerGenerator())
    result = service.search("   ")
    assert result.hits == [] and result.answer is None


def test_null_generator_keeps_answer_none():
    service = SearchService(FakeEmbedder(), FakeIndex([hit(0.9)]), NullAnswerGenerator())
    assert service.search("frage").answer is None


def test_generator_is_skipped_when_nothing_was_found():
    generator = RecordingGenerator()
    service = SearchService(FakeEmbedder(), FakeIndex([]), generator)
    result = service.search("frage")
    assert result.answer is None and generator.calls == 0


def test_generator_receives_hits_and_answer_is_returned():
    generator = RecordingGenerator()
    service = SearchService(FakeEmbedder(), FakeIndex([hit(0.9)]), generator)
    result = service.search("frage")
    assert result.answer == Answer(text="antwort", source_indexes=[0])
