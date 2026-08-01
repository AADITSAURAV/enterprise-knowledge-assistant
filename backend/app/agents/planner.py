from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from app.agents.state import AgentState
from app.core.llm import invoke_with_fallback

PLANNER_SYSTEM_PROMPT = """You are the planning stage of a document search assistant.
Break the user's question into 1 to 3 short, focused search queries that would
each retrieve relevant passages from a company knowledge base (HR policies,
security procedures, cloud infrastructure docs).

If prior conversation turns are provided, use them ONLY to resolve what the
current question refers to (e.g. "what about sick leave?" after a question
about annual leave) - do not answer the prior turns again.

Rules:
- Output ONLY the search queries, one per line.
- No numbering, no explanation, no extra text.
- If the question is already simple and specific, output it unchanged as the only line.
- Maximum 3 lines."""


def _format_history(chat_history: list[tuple[str, str]]) -> str:
    if not chat_history:
        return ""
    recent = chat_history[-4:]
    lines = [f"{role}: {content}" for role, content in recent]
    return "Recent conversation:\n" + "\n".join(lines) + "\n\n"


def plan(state: AgentState) -> AgentState:
    question = state["question"]
    history_block = _format_history(state.get("chat_history") or [])
    user_content = f"{history_block}Current question: {question}"

    messages = [SystemMessage(content=PLANNER_SYSTEM_PROMPT), HumanMessage(content=user_content)]
    raw_output, provider = invoke_with_fallback(messages)

    sub_questions = [line.strip("-• ").strip() for line in raw_output.splitlines() if line.strip()]
    sub_questions = sub_questions[:3] or [question]

    trace_entry = {
        "agent": "planner",
        "detail": f"Decomposed into {len(sub_questions)} search quer{'y' if len(sub_questions) == 1 else 'ies'}",
    }
    return {"sub_questions": sub_questions, "trace": state.get("trace", []) + [trace_entry], "provider_used": provider}
