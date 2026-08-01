"""
Document loading and chunking.

load_and_chunk_directory() walks a directory, reads every supported file
(.txt, .md, .pdf, .docx), and splits each into overlapping chunks sized for
retrieval - small enough that a chunk stays topically focused, with enough
overlap that we don't cut a sentence's context in half at a chunk boundary.

Every chunk carries metadata (source filename, chunk index) so citation
logic downstream can always point back to *where* an answer came from.
"""

from __future__ import annotations

from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader
from docx import Document as DocxDocument

from app.config import settings

SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf", ".docx"}


def _read_txt_or_md(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _read_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def _read_docx(path: Path) -> str:
    doc = DocxDocument(str(path))
    return "\n".join(p.text for p in doc.paragraphs)


_READERS = {
    ".txt": _read_txt_or_md,
    ".md": _read_txt_or_md,
    ".pdf": _read_pdf,
    ".docx": _read_docx,
}


def load_and_chunk_directory(directory: str | Path) -> list[Document]:
    """Read every supported file in directory and split into chunks."""
    directory = Path(directory)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )

    all_chunks: list[Document] = []
    for path in sorted(directory.iterdir()):
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        text = _READERS[path.suffix.lower()](path)
        if not text.strip():
            continue

        chunks = splitter.split_text(text)
        for i, chunk in enumerate(chunks):
            all_chunks.append(
                Document(
                    page_content=chunk,
                    metadata={"source": path.name, "chunk_index": i},
                )
            )

    return all_chunks
