"""
Vector store wrapper around ChromaDB.

get_vectorstore() returns a LangChain Chroma instance, persisted to disk at
settings.chroma_persist_dir, using our local embedding model. This is the
one place in the app that touches Chroma directly - the Retriever Agent
calls this function, never chromadb itself.
"""

from __future__ import annotations

from langchain_chroma import Chroma

from app.config import settings
from app.core.embeddings import get_embeddings

_vectorstore: Chroma | None = None


def get_vectorstore() -> Chroma:
    global _vectorstore
    if _vectorstore is None:
        _vectorstore = Chroma(
            collection_name=settings.chroma_collection_name,
            embedding_function=get_embeddings(),
            persist_directory=settings.chroma_persist_dir,
        )
    return _vectorstore
