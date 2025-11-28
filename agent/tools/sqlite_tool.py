import sqlite3
from pathlib import Path

DB_PATH = Path("data/northwind.sqlite")

def execute_sql(sql: str):
    """
    Execute SQL and return {"rows": [tuple|dict...], "columns": [...]}.
    If there are zero rows, returns {"rows": [], "columns": columns}.
    """
    if not sql:
        return {}
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found at: {DB_PATH}")

    conn = sqlite3.connect(str(DB_PATH))
    # Return rows as sqlite3.Row objects (dict-like)
    conn.row_factory = sqlite3.Row

    # Make TEXT decoding resilient (if some bytes appear)
    def _text_factory(x):
        if isinstance(x, bytes):
            return x.decode("utf-8", "replace")
        return x
    conn.text_factory = _text_factory

    cur = conn.cursor()
    try:
        cur.execute(sql)
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description] if cur.description else []
        # Convert sqlite3.Row to list-of-dicts for convenience
        rows_out = []
        for r in rows:
            if isinstance(r, sqlite3.Row):
                rows_out.append({k: r[k] for k in r.keys()})
            else:
                rows_out.append(tuple(r))
        return {"rows": rows_out, "columns": cols}
    finally:
        cur.close()
        conn.close()
