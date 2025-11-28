import json, sqlite3, sys
from pathlib import Path

IN = Path("outputs_hybrid.jsonl")
OUT = Path("outputs_hybrid_fixed.jsonl")
DB = Path("data/northwind.sqlite")

def run_sql(sql):
    if not DB.exists():
        return {"error":"db_missing"}
    try:
        conn = sqlite3.connect(DB)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description] if cur.description else []
        out_rows = []
        for r in rows:
            if isinstance(r, sqlite3.Row):
                out_rows.append({k: r[k] for k in r.keys()})
            else:
                out_rows.append(tuple(r))
        cur.close()
        conn.close()
        return {"rows": out_rows, "columns": cols}
    except Exception as e:
        return {"error": str(e)}

with IN.open("r", encoding="utf-8") as fin, OUT.open("w", encoding="utf-8") as fout:
    for line in fin:
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception as e:
            # keep broken line as-is
            fout.write(line + "\n")
            continue

        if obj.get("final_answer") is None:
            sql = obj.get("sql", "") or ""
            if sql.strip():
                res = run_sql(sql)
                if res.get("rows") is not None and len(res.get("rows"))>0:
                    obj["final_answer"] = {"rows": res["rows"], "note":"populated from DB on re-run"}
                elif res.get("rows") is not None:
                    obj["final_answer"] = {"rows": [], "note":"SQL executed but returned zero rows"}
                else:
                    obj["final_answer"] = {"rows": [], "note":"SQL execution error", "error": res.get("error")}
            else:
                obj["final_answer"] = {"note":"no sql provided; fallback: check citations", "citations": obj.get("citations", [])}
        fout.write(json.dumps(obj, ensure_ascii=False) + "\n")
