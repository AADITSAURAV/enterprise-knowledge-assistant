from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from app.agents.state import AgentState
from app.core.llm import invoke_with_fallback

GENERATOR_SYSTEM_PROMPT = """You are an enterprise knowledge assistant. Answer
the user's question using ONLY the provided summary, which was already
verified against source documents. Write a clear, direct answer in 2-5
sentences. After each sentence that uses a fact, cite its source in square
brackets using the ACTUAL filename shown next to that fact in the summary -
for example: [hr_leave_policy.md]. Never write the literal words
"source_filename" - always substitute the real filename. Do not add
information beyond what's in the summary."""


def _unique_sources(docs) -> list[dict]:
    seen = set()
    sources = []
    for doc in docs:
        name = doc.metadata.get("source")
        if name and name not in seen:
            seen.add(name)
            sources.append({"filename": name})
    return sources


def generate(state: AgentState) -> AgentState:
    docs = state.get("retrieved_docs") or []
    summary = state.get("summary", "")
    fact_check_passed = state.get("fact_check_passed", False)

    if not docs or not summary:
        answer = "I couldn't find anything relevant to that question in the company documents I have access to."
        return {"final_answer": answer, "sources": [], "trace": state.get("trace", []) + [{"agent": "generator", "detail": "No grounded content available - declined to answer"}]}

    if not fact_check_passed:
        answer = (
            "I found related information, but couldn't fully verify it against the source documents, "
            "so I don't want to state it as fact. Here's what was found for you to confirm manually: " + summary
        )
        sources = _unique_sources(docs)
        return {"final_answer": answer, "sources": sources, "trace": state.get("trace", []) + [{"agent": "generator", "detail": "Fact check failed - returned caveated answer"}]}

    user_content = f"Question: {state['question']}\n\nVerified summary:\n{summary}"
    messages = [SystemMessage(content=GENERATOR_SYSTEM_PROMPT), HumanMessage(content=user_content)]
    answer, provider = invoke_with_fallback(messages)
    sources = _unique_sources(docs)

    trace_entry = {"agent": "generator", "detail": f"Generated final answer citing {len(sources)} source(s)"}
    return {"final_answer": answer, "sources": sources, "trace": state.get("trace", []) + [trace_entry], "provider_used": provider}
