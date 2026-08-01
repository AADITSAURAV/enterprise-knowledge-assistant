"""
CLI ingestion script.

Walks data/documents/, chunks every file, embeds the chunks, and stores
them in the Chroma vector store. Run this once after adding or changing
documents:

    python -m app.ingestion.ingest

This is intentionally a separate, one-off script rather than something
that runs on every API request - ingestion is a batch job, not a hot path.
"""

from __future__ import annotations

from app.core.document_loader import load_and_chunk_directory
from app.core.vectorstore import get_vectorstore

DOCUMENTS_DIR = "data/documents"


def main() -> None:
    chunks = load_and_chunk_directory(DOCUMENTS_DIR)
    if not chunks:
        print(f"No documents found in {DOCUMENTS_DIR}. Add .txt/.md/.pdf/.docx files and re-run.")
        return

    vectorstore = get_vectorstore()
    ids = [f"{chunk.metadata['source']}::{chunk.metadata['chunk_index']}" for chunk in chunks]
    vectorstore.add_documents(chunks, ids=ids)

    print(f"Ingested {len(chunks)} chunks from {DOCUMENTS_DIR} into Chroma.")
    sources = sorted({chunk.metadata["source"] for chunk in chunks})
    for source in sources:
        count = sum(1 for c in chunks if c.metadata["source"] == source)
        print(f"  - {source}: {count} chunks")


if __name__ == "__main__":
    main()
