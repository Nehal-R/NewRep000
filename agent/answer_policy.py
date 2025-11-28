from agent.router import route_question
from agent.retrieval import load_docs, retrieve
import re

# load documents once
DOCS = load_docs()

def extract_numeric_days(text):
    """
    Try to extract an integer number of days from the policy text.
    Returns int or None.
    """
    m = re.search(r"(\d{1,3})\s+days", text)
    if m:
        return int(m.group(1))
    return None

def answer_policy_question(q):
    """
    Return a structured answer for policy questions:
    {
      "final_answer": ...,
      "sql": "",
      "confidence": float,
      "explanation": str,
      "citations": [chunk_id,...]
    }
    """
    mode = route_question(q)
    if mode not in ("policy", "hybrid"):
        return {
            "error": "Not a policy question according to router.",
            "mode": mode
        }

    results = retrieve(q, DOCS, top_k=3)
    if not results:
        return {
            "final_answer": None,
            "sql": "",
            "confidence": 0.0,
            "explanation": "No matching document found.",
            "citations": []
        }

    top = results[0]
    text = top["text"]

    days = extract_numeric_days(text)
    if days is not None:
        final_answer = days
        explanation = f"Policy states return window is {days} days."
        confidence = min(0.9, 0.4 + 0.1 * top["score"])
    else:
        final_answer = text
        explanation = "Answer taken from policy document."
        confidence = min(0.8, 0.3 + 0.05 * top["score"])

    return {
        "final_answer": final_answer,
        "sql": "",
        "confidence": round(confidence, 2),
        "explanation": explanation,
        "citations": [top["chunk_id"]]
    }

if __name__ == "__main__":
    q = "How many days can I return unopened beverages?"
    print(answer_policy_question(q))
