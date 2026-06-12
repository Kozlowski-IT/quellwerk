"""Loads the corpus: every *.md file in a directory becomes a RawDocument."""
from pathlib import Path

from ..domain.models import RawDocument


class MarkdownDirectorySource:
    def __init__(self, directory: Path) -> None:
        self._directory = directory

    def load(self) -> list[RawDocument]:
        documents = []
        for path in sorted(self._directory.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            title = next(
                (
                    line.removeprefix("# ").strip()
                    for line in text.splitlines()
                    if line.startswith("# ")
                ),
                path.stem,
            )
            documents.append(RawDocument(name=path.stem, title=title, text=text))
        return documents
