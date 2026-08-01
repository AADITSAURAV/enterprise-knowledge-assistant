from __future__ import annotations

from langgraph.graph import StateGraph, END

from app.agents.state import AgentState
from app.agents.planner import plan
from app.agents.retriever import retrieve
from app.agents.summarizer import summarize
from app.agents.fact_checker import fact_check
from app.agents.generator import generate

_compiled_graph = None


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("planner", plan)
    graph.add_node("retriever", retrieve)
    graph.add_node("summarizer", summarize)
    graph.add_node("fact_checker", fact_check)
    graph.add_node("generator", generate)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "retriever")
    graph.add_edge("retriever", "summarizer")
    graph.add_edge("summarizer", "fact_checker")
    graph.add_edge("fact_checker", "generator")
    graph.add_edge("generator", END)
    return graph.compile()


def get_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
    return _compiled_graph


def run_pipeline(question: str, chat_history=None) -> AgentState:
    graph = get_graph()
    initial_state: AgentState = {"question": question, "chat_history": chat_history or [], "trace": []}
    return graph.invoke(initial_state)


def stream_pipeline(question: str, chat_history=None):
    """
    Runs the pipeline via LangGraph's streaming API instead of a single
    blocking invoke(). Yields one {"type": "step", ...} event per agent as
    it completes - this is what powers the live agent-trace UI - then a
    final {"type": "final", "state": ...} event with the complete result,
    used to build the HTTP response and persist to the database.
    """
    graph = get_graph()
    initial_state: AgentState = {"question": question, "chat_history": chat_history or [], "trace": []}

    accumulated_state: AgentState = dict(initial_state)
    for chunk in graph.stream(initial_state, stream_mode="updates"):
        node_name, node_update = next(iter(chunk.items()))
        accumulated_state.update(node_update)
        trace_list = node_update.get("trace")
        if trace_list:
            latest = trace_list[-1]
            yield {"type": "step", "agent": latest["agent"], "detail": latest["detail"]}

    yield {"type": "final", "state": accumulated_state}
