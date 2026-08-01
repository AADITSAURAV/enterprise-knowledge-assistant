from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from app.agents.state import AgentState
from app.core.llm import invoke_with_fallback

SUMMARIZER_SYSTEM_PROMPT = """You summarize retrieved company document excerpts
for a downstream fact-checking step. Given a question and excerpts, write a
short factual summary (3-6 sentences) of ONLY the information in the excerpts
that is relevant to the question. Do not add outside knowledge. Do not answer
the question directly - just summarize what the excerpts say."""


def summarize(state: AgentState) -> AgentState:
    docs = state.get("retrieved_docs") or []
    if not docs:
        return {"summary": "", "trace": state.get("trace", []) + [{"agent": "summarizer", "detail": "No retrieved chunks to summarize."}]}

    excerpts = "\n\n".join(f"[{doc.metadata.get('source')}]\n{doc.page_content}" for doc in docs)
    user_content = f"Question: {state['question']}\n\nExcerpts:\n{excerpts}"
    messages = [SystemMessage(content=SUMMARIZER_SYSTEM_PROMPT), HumanMessage(content=user_content)]
    summary, provider = invoke_with_fallback(messages)

    trace_entry = {"agent": "summarizer", "detail": f"Condensed {len(docs)} chunks into a summary"}
    return {"summary": summary, "trace": state.get("trace", []) + [trace_entry], "provider_used": provider}
