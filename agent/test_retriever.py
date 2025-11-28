from retrieval import load_docs, retrieve

docs = load_docs()
q = "How many days can I return unopened beverages?"
res = retrieve(q, docs, top_k=5)
print("Query:", q)
for r in res:
    print("-", r["chunk_id"], "| score:", r["score"])
    print("  ", r["text"][:200].replace("\\n"," "), "...")
