"""
Simple BM25-based document retriever over the docs/ directory.

Strips any UTF-8 BOM from files so chunk text is clean.
"""

import re
from pathlib import Path

from rank_bm25 import BM25Okapi


def _load_documents(docs_dir: str = "docs"):
    all_chunks = []
    exts = {".md", ".txt"}

    for file_path in Path(docs_dir).rglob("*"):
        if file_path.suffix.lower() in exts:
            try:
                content = file_path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                content = file_path.read_text(encoding="utf-8", errors="ignore")

            # Remove BOM if present
            if content.startswith("\ufeff"):
                content = content.lstrip("\ufeff")

            pieces = re.split(r"\n\s*\n", content)
            for i, chunk in enumerate(pieces):
                chunk = chunk.strip()
                if not chunk:
                    continue
                chunk_id = f"{file_path.name}::chunk{i}"
                all_chunks.append(
                    {
                        "text": chunk,
                        "chunk_id": chunk_id,
                        "source": file_path.name,
                    }
                )
    return all_chunks


DOCUMENTS = _load_documents()

if DOCUMENTS:
    tokenized_corpus = [d["text"].lower().split() for d in DOCUMENTS]
    BM25_RETRIEVER = BM25Okapi(tokenized_corpus)
else:
    BM25_RETRIEVER = None
    print("WARNING: No documents loaded from docs/ for retrieval.")


def retrieval_tool(question: str, top_k: int = 2):
    if BM25_RETRIEVER is None or not DOCUMENTS:
        return []

    query_tokens = question.lower().split()
    scores = BM25_RETRIEVER.get_scores(query_tokens)
    ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)

    results = []
    for idx, score in ranked:
        if len(results) >= top_k:
            break
        if score <= 0:
            break
        doc = DOCUMENTS[idx].copy()
        doc["score"] = float(score)
        results.append(doc)

    return results


if __name__ == "__main__":
    print(f"Loaded {len(DOCUMENTS)} chunks from docs/")
    test_q = "How many days can I return unopened beverages?"
    res = retrieval_tool(test_q, top_k=2)
    for r in res:
        print(r["chunk_id"], r["text"][:120])
