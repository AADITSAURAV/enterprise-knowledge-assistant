from __future__ import annotations

from typing import TypedDict
from langchain_core.documents import Document


class AgentState(TypedDict, total=False):
    question: str
    chat_history: list[tuple[str, str]]

    sub_questions: list[str]
    retrieved_docs: list[Document]
    summary: str
    fact_check_passed: bool
    fact_check_notes: str
    final_answer: str
    sources: list[dict]
    provider_used: str
    trace: list[dict]
