"""
Real end-to-end test of the agent pipeline against your local Ollama server
and your ingested company documents. No mocking. On CPU-only hardware this
can take 20 seconds to a couple minutes - that's normal for a local 8B model
making 4 sequential LLM calls.
"""

import time
from app.agents.orchestrator import run_pipeline

question = "What is the company's leave policy?"

print(f"Question: {question}")
print("Running pipeline (this may take a while on first run)...")
print()

start = time.time()
result = run_pipeline(question)
elapsed = time.time() - start

print(f"--- Done in {elapsed:.1f}s ---")
print()
print("Final answer:")
print(result["final_answer"])
print()
print("Sources:", [s["filename"] for s in result["sources"]])
print()
print("Agent trace:")
for step in result["trace"]:
    print(f"  [{step['agent']}] {step['detail']}")
print()
print("Fact check notes:", result.get("fact_check_notes"))
