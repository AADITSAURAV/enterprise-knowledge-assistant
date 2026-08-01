"""
Manual test of the agent graph wiring using fake LLM/vectorstore responses,
so it runs instantly with no Ollama dependency. Confirms the pipeline logic
(state flows correctly node to node) - not real answer quality.
"""

from unittest.mock import patch
from langchain_core.documents import Document

import app.agents.orchestrator


def fake_invoke(messages):
    system_text = messages[0].content
    if "planning stage" in system_text:
        return ("How many annual leave days do employees get?", "mock")
    if "summarize retrieved" in system_text:
        return ("Employees get 20 days of paid annual leave per year, accrued monthly.", "mock")
    if "strict fact checker" in system_text:
        return ("GROUNDED: yes", "mock")
    if "enterprise knowledge assistant" in system_text:
        return ("Employees receive 20 days of paid annual leave per year [hr_leave_policy.md].", "mock")
    return ("unexpected prompt", "mock")


fake_doc = Document(
    page_content="Employees get 20 days of paid annual leave per year.",
    metadata={"source": "hr_leave_policy.md", "chunk_index": 0},
)


def fake_get_vectorstore():
    class FakeVS:
        def similarity_search(self, query, k):
            return [fake_doc]
    return FakeVS()


with patch("app.agents.planner.invoke_with_fallback", fake_invoke), \
     patch("app.agents.summarizer.invoke_with_fallback", fake_invoke), \
     patch("app.agents.fact_checker.invoke_with_fallback", fake_invoke), \
     patch("app.agents.generator.invoke_with_fallback", fake_invoke), \
     patch("app.agents.retriever.get_vectorstore", fake_get_vectorstore):

    from app.agents.orchestrator import run_pipeline
    result = run_pipeline("What is the leave policy?")

    print("Final answer:", result["final_answer"])
    print("Sources:", result["sources"])
    print()
    print("Agent trace:")
    for step in result["trace"]:
        print(f"  {step['agent']}: {step['detail']}")
