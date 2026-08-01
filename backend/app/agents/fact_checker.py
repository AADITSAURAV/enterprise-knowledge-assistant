from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from app.agents.state import AgentState
from app.core.llm import invoke_with_fallback

FACT_CHECK_SYSTEM_PROMPT = """You are a strict fact checker. You are given a
summary and the original source excerpts it was supposedly based on.

Respond with exactly one line, in this format:
GROUNDED: yes|no

Answer "no" only if the summary contains a specific claim (a number, date,
policy, or fact) that does NOT appear in the source excerpts. Minor
rewording is fine and should be marked "yes"."""


def fact_check(state: AgentState) -> AgentState:
    summary = state.get("summary", "")
    docs = state.get("retrieved_docs") or []

    if not summary or not docs:
        return {
            "fact_check_passed": False,
            "fact_check_notes": "No summary or no source excerpts to verify against.",
            "trace": state.get("trace", []) + [{"agent": "fact_checker", "detail": "Skipped - nothing to verify"}],
        }

    excerpts = "\n\n".join(doc.page_content for doc in docs)
    user_content = f"Summary:\n{summary}\n\nSource excerpts:\n{excerpts}"
    messages = [SystemMessage(content=FACT_CHECK_SYSTEM_PROMPT), HumanMessage(content=user_content)]
    verdict, provider = invoke_with_fallback(messages)
    passed = "yes" in verdict.strip().lower()

    trace_entry = {
        "agent": "fact_checker",
        "detail": "Summary is grounded in sources" if passed else "Flagged: summary may contain unsupported claims",
    }
    return {"fact_check_passed": passed, "fact_check_notes": verdict.strip(), "trace": state.get("trace", []) + [trace_entry], "provider_used": provider}
