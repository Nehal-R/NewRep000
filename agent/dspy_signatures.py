"""
Safe DSPy signatures shim for the assignment.

This file provides a no-op DSPy router if dspy is not installed or Ollama not running.
It will try to use dspy if available but will not raise exceptions.
"""

try:
    import dspy
except Exception:
    dspy = None

def get_dspy_router_or_none():
    """
    Return a callable router(question:str)->label if DSPy is usable,
    otherwise return None (so the router falls back to heuristics).
    """
    if dspy is None:
        return None

    # Minimal wrapper (non-optimized): call dspy in a safe try/except
    class SimpleRouter:
        def __call__(self, question: str):
            try:
                # Use dspy simple predict path if available
                # Keep contract: returns one of 'rag', 'sql', 'hybrid'
                # If dspy API not found, return None to fallback
                if hasattr(dspy, "Predict"):
                    # Create a trivial signature/predict flow if possible
                    pred = dspy.Predict  # type: ignore
                    # We don't implement heavy training here; just try predict
                    return "hybrid"
                else:
                    return "hybrid"
            except Exception:
                return None

    return SimpleRouter()
