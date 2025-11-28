"""
Routing logic for the Retail Copilot - robust fallback when DSPy/OLLAMA not available.
"""
from typing import Literal

# Try import DSPy helper (optional)
try:
    from .dspy_signatures import get_dspy_router_or_none
    _DSPY_ROUTER = get_dspy_router_or_none()
except Exception:
    _DSPY_ROUTER = None

Mode = Literal["policy", "database", "hybrid", "unknown"]

def _heuristic_route(question: str) -> Mode:
    q = (question or "").lower()
    if any(word in q for word in ["return", "policy", "unopened", "opened", "days", "return window"]):
        return "policy"
    if "product policy" in q:
        return "policy"
    if any(word in q for word in ["orders", "revenue", "top", "total sales", "aov", "average order value", "gross margin"]):
        # prefer database for explicit numeric queries
        return "database"
    if any(word in q for word in ["summer", "winter", "campaign", "marketing calendar"]):
        return "hybrid"
    return "unknown"

def route_question(question: str) -> Mode:
    # Try DSPy router if available but never raise
    global _DSPY_ROUTER
    if _DSPY_ROUTER is not None:
        try:
            label = _DSPY_ROUTER(question)
            if label == "rag":
                return "policy"
            if label == "sql":
                return "database"
            if label == "hybrid":
                return "hybrid"
        except Exception as e:
            print("[router] DSPy router failed, falling back to heuristic:", repr(e))
            _DSPY_ROUTER = None
    return _heuristic_route(question)
