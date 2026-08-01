from __future__ import annotations

from langchain_core.documents import Document

from app.agents.state import AgentState
from app.config import settings
from app.core.vectorstore import get_vectorstore


def retrieve(state: AgentState) -> AgentState:
    vectorstore = get_vectorstore()
    sub_questions = state.get("sub_questions") or [state["question"]]

    seen_keys: set[tuple[str, int]] = set()
    retrieved_docs: list[Document] = []

    for sub_question in sub_questions:
        # similarity_search_with_score returns (Document, distance) pairs.
        # Chroma's default metric is a distance: LOWER score = more similar.
        results = vectorstore.similarity_search_with_score(sub_question, k=settings.retrieval_top_k)
        for doc, score in results:
            if settings.retrieval_score_threshold is not None and score > settings.retrieval_score_threshold:
                continue  # too dissimilar to be genuinely relevant - skip it

            key = (doc.metadata.get("source"), doc.metadata.get("chunk_index"))
            if key not in seen_keys:
                seen_keys.add(key)
                retrieved_docs.append(doc)

    trace_entry = {
        "agent": "retriever",
        "detail": f"Retrieved {len(retrieved_docs)} unique chunks from {len(sub_questions)} quer{'y' if len(sub_questions) == 1 else 'ies'}",
    }
    return {"retrieved_docs": retrieved_docs, "trace": state.get("trace", []) + [trace_entry]}
