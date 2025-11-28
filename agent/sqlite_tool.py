import sqlite3, os

DB_PATH_DEFAULT = os.path.join("data", "northwind.sqlite")

def run_sql(sql, db_path=DB_PATH_DEFAULT):
    """
    Safely execute a SELECT SQL statement and return a dict:
    { "cols": [...], "rows": [...], "error": None or message }
    """
    if not sql.strip().lower().startswith("select"):
        return {"cols": [], "rows": [], "error": "Only SELECT statements are allowed."}
    if not os.path.exists(db_path):
        return {"cols": [], "rows": [], "error": f"DB not found at {db_path}"}
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description] if cur.description else []
        return {"cols": cols, "rows": rows, "error": None}
    except Exception as e:
        return {"cols": [], "rows": [], "error": str(e)}
    finally:
        if conn is not None:
            conn.close()
