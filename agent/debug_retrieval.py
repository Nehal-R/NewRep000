from retrieval import load_docs, score_chunk, retrieve
import pprint

docs = load_docs()
pprint.pprint({"loaded_docs": list(docs.keys())})

query = "How many days can I return unopened beverages?"
print("QUERY:", query)
tokens = [t for t in __import__("re").findall(r"\w+", query.lower())]
print("Query tokens:", tokens)

# show chunks and their raw text
for fn, chunks in docs.items():
    print("DOCUMENT:", fn)
    for i, c in enumerate(chunks):
        print(" CHUNK ID:", f"{fn}::chunk{i}")
        print("  TEXT:", repr(c))
        s = score_chunk(query, c)
        print("  SCORE:", s)
        print("  --")
print()
print("Top retrieve() results:")
res = retrieve(query, docs, top_k=5)
import json
print(json.dumps(res, indent=2, ensure_ascii=False))
