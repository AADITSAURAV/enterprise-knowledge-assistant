"""
Diagnostic: shows real similarity scores for a clearly on-topic query and a
clearly off-topic query, so we can see the natural separation and pick a
sensible retrieval_score_threshold. Chroma's default metric is a distance -
lower score means more similar.
"""

from app.core.vectorstore import get_vectorstore

vs = get_vectorstore()

for query in [
    "How many vacation days do employees get?",       # on-topic: HR
    "What is the escalation process for a breach?",     # on-topic: security
    "What is the capital of France?",                   # off-topic
]:
    print(f"Query: {query!r}")
    results = vs.similarity_search_with_score(query, k=5)
    for doc, score in sorted(results, key=lambda r: r[1]):
        print(f"  score={score:.4f}  source={doc.metadata.get('source')}  chunk={doc.metadata.get('chunk_index')}")
    print()
