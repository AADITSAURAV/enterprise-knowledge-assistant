"""
Manual smoke test for the LLM abstraction layer. Not picked up by pytest
(pytest only collects test_*.py) - run by hand any time you touch llm.py:

    python check_llm_manual.py
"""

from langchain_core.messages import HumanMessage

from app.core.llm import invoke_with_fallback, LLMUnavailableError

try:
    text, provider = invoke_with_fallback(
        [HumanMessage(content="Reply with exactly: Enterprise Knowledge Assistant is online.")]
    )
    print(f"LLM responded via '{provider}':")
    print(text)
except LLMUnavailableError as exc:
    print("No LLM is currently reachable (expected if Ollama isn't running")
    print("and no cloud API key is set in .env). Error returned to caller:")
    print(f"  {exc}")
