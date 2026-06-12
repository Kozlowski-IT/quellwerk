from quellwerk.ingestion.domain.chunker import MAX_CHUNK_CHARS, chunk_document
from quellwerk.ingestion.domain.models import RawDocument

DOC = RawDocument(
    name="urlaub",
    title="Urlaubsregelung",
    text=(
        "# Urlaubsregelung\n"
        "Allgemeine Hinweise vorab.\n"
        "## Anspruch\n"
        "Jede Vollzeitkraft hat 30 Urlaubstage.\n"
        "## Beantragung\n"
        "Urlaub wird im Portal beantragt.\n"
    ),
)


def test_splits_by_sections_and_keeps_metadata():
    chunks = chunk_document(DOC)
    assert [c.section for c in chunks] == ["Einleitung", "Anspruch", "Beantragung"]
    assert all(c.document == "urlaub" and c.title == "Urlaubsregelung" for c in chunks)
    assert "30 Urlaubstage" in chunks[1].text


def test_document_title_line_is_not_part_of_chunks():
    chunks = chunk_document(DOC)
    assert all("# Urlaubsregelung" not in c.text for c in chunks)


def test_overlong_sections_split_at_paragraphs():
    paragraph = "Satz. " * 60  # ~360 chars
    text = "## Lang\n" + "\n\n".join([paragraph] * 6)
    chunks = chunk_document(RawDocument(name="d", title="D", text=text))
    assert len(chunks) > 1
    assert all(len(c.text) <= MAX_CHUNK_CHARS for c in chunks)
    assert all(c.section == "Lang" for c in chunks)
