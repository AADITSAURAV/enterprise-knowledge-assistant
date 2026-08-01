"""
Embedding model wrapper.

Wraps a local sentence-transformers model behind LangChain's Embeddings
interface (embed_documents / embed_query), so Chroma - and anything else in
LangChain - can use it without knowing it's not a hosted API.

The model downloads once from Hugging Face on first use (~90MB for the
default model) and is cached on disk afterward, so it works fully offline
after that first run.
"""

from __future__ import annotations

from langchain_core.embeddings import Embeddings
from sentence_transformers import SentenceTransformer

from app.config import settings


class SentenceTransformerEmbeddings(Embeddings):
    """Adapts a local sentence-transformers model to LangChain's Embeddings interface."""

    def __init__(self, model_name: str) -> None:
        self._model = SentenceTransformer(model_name)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        vectors = self._model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
        return vectors.tolist()

    def embed_query(self, text: str) -> list[float]:
        vector = self._model.encode(text, show_progress_bar=False, convert_to_numpy=True)
        return vector.tolist()


_embeddings: SentenceTransformerEmbeddings | None = None


def get_embeddings() -> SentenceTransformerEmbeddings:
    """Return a cached embedding model instance, building it on first call."""
    global _embeddings
    if _embeddings is None:
        _embeddings = SentenceTransformerEmbeddings(settings.embedding_model_name)
    return _embeddings
