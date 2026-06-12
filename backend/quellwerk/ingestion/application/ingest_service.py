"""Use case: ingest all documents into the searchable store."""
from ..domain.chunker import chunk_document
from ..domain.ports import ChunkWriter, DocumentSource, PassageEmbedder


class IngestService:
    def __init__(
        self,
        source: DocumentSource,
        embedder: PassageEmbedder,
        writer: ChunkWriter,
    ) -> None:
        self._source = source
        self._embedder = embedder
        self._writer = writer

    def run(self) -> int:
        """Chunk, embed and store every document. Returns the chunk count."""
        chunks = [
            chunk
            for doc in self._source.load()
            for chunk in chunk_document(doc)
        ]
        embeddings = self._embedder.embed_passages([c.text for c in chunks])
        return self._writer.replace_all(chunks, embeddings)
