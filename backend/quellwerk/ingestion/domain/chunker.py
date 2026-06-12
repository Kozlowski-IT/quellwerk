"""Pure chunking logic: markdown → section chunks. No I/O, no frameworks."""
from .models import Chunk, RawDocument

MAX_CHUNK_CHARS = 1200


def chunk_document(doc: RawDocument) -> list[Chunk]:
    """Split a markdown document into one chunk per section.

    Sections are delimited by '##' headings; the intro before the first
    heading becomes its own chunk. Overlong sections are split at paragraph
    boundaries so embeddings stay focused.
    """
    chunks: list[Chunk] = []
    section = "Einleitung"
    buffer: list[str] = []

    def flush() -> None:
        text = "\n".join(buffer).strip()
        buffer.clear()
        if not text:
            return
        for part in _split_long(text):
            chunks.append(
                Chunk(document=doc.name, title=doc.title, section=section, text=part)
            )

    for line in doc.text.splitlines():
        if line.startswith("## "):
            flush()
            section = line.removeprefix("## ").strip()
        elif line.startswith("# "):
            continue  # document title, already captured
        else:
            buffer.append(line)
    flush()
    return chunks


def _split_long(text: str) -> list[str]:
    if len(text) <= MAX_CHUNK_CHARS:
        return [text]
    parts: list[str] = []
    current = ""
    for paragraph in text.split("\n\n"):
        candidate = f"{current}\n\n{paragraph}".strip()
        if current and len(candidate) > MAX_CHUNK_CHARS:
            parts.append(current)
            current = paragraph
        else:
            current = candidate
    if current:
        parts.append(current)
    return parts
