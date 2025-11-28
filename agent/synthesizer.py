import math

def __robust_extract(rows, g):
    # return first value robustly from rows which may be list-of-dicts, list-of-tuples, or scalars
    if not rows:
        return None
    first = rows[0]
    from collections.abc import Mapping
    if isinstance(first, Mapping):
        # try named columns from nearby variables 'columns' or 'cols'
        cols = g.get("columns") or g.get("cols")
        if isinstance(cols, (list, tuple)) and len(cols) > 0:
            return first.get(cols[0], next(iter(first.values()), None))
        return next(iter(first.values()), None)
    if isinstance(first, (list, tuple)):
        return first[0] if len(first) > 0 else None
    return first
from typing import List, Dict, Any, Set, Optional

def _rows_to_list_of_dicts(rows, columns):
    if not rows:
        return []
    return [dict(zip(columns, row)) for row in rows]

def build_final_output(
    question: str,
    mode: str,
    docs_used: List[Dict[str, Any]],
    tables_used: Set[str],
    sql: str,
    sql_result: Dict[str, Any],
    format_hint: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Build a standard final_output dict. Keeps signatures stable:
    {
      "final_answer": ...,
      "sql": ...,
      "confidence": 0.0..1.0,
      "explanation": "...",
      "citations": [...],
      "id": optional
    }
    format_hint is optional; when provided we try to honor types.
    """

    out: Dict[str, Any] = {}
    # Default confidence heuristics
    confidence = 0.5

    # 1) If SQL result is present and contains rows, convert to structured answer
    if sql and sql_result.get("rows"):
        rows = sql_result.get("rows", [])
        cols = sql_result.get("columns", [])
        # If single row + single column, return scalar
        if len(rows) == 1 and len(cols) == 1:
            val = __robust_extract(rows, globals())
            # Try numeric cast for floats/ints
            try:
                # sqlite returns numbers as Python numbers if numeric
                if isinstance(val, (int, float)):
                    out["final_answer"] = float(val) if isinstance(val, float) else val
                else:
                    out["final_answer"] = val
            except Exception:
                out["final_answer"] = val
        else:
            # Return list of dicts
            out["final_answer"] = _rows_to_list_of_dicts(rows, cols)
        out["sql"] = sql
        confidence = 0.8
        out["explanation"] = "Answer computed from database."
    else:
        # No SQL result -> fallback to documents
        # If docs_used contains chunks, join top chunk(s)
        if docs_used:
            # docs_used may be list of dicts or string names; safe extraction:
            top_texts = []
            for d in docs_used[:3]:
                if isinstance(d, dict):
                    top_texts.append(d.get("text", ""))
                else:
                    top_texts.append(str(d))
            out["final_answer"] = "\n\n".join(top_texts).strip()
            out["sql"] = sql or ""
            out["explanation"] = "No SQL result available; returning best-effort from documents."
            confidence = 0.6
        else:
            out["final_answer"] = None
            out["sql"] = sql or ""
            out["explanation"] = "No answer could be produced."
            confidence = 0.0

    # Always include citations (top 3)
    out["citations"] = [ (d.get("chunk_id") if isinstance(d, dict) else str(d)) for d in (docs_used or []) ][:3]

    out["confidence"] = round(min(1.0, max(0.0, float(confidence))), 2)
    return out
