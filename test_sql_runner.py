import json, sqlite3
from pathlib import Path
IN = Path("outputs_hybrid.jsonl")
DB = Path("data/northwind.sqlite")
if not IN.exists() or not DB.exists():
    print("missing outputs or db"); raise SystemExit(1)
conn = sqlite3.connect(str(DB)); conn.row_factory = sqlite3.Row
cur = conn.cursor()
with IN.open("r",encoding="utf-8") as f:
    for i,line in enumerate(f, start=1):
        o=json.loads(line)
        id=o.get("id","no-id")
        sql=o.get("sql","")
        print(f'--- [{i}] id={id}')
        if not sql.strip():
            print("  SQL: none")
            continue
        try:
            cur.execute(sql)
            rows=cur.fetchall()
            print("  Rows returned:", len(rows))
            if len(rows)>0:
                r=rows[0]
                if isinstance(r, sqlite3.Row):
                    print("  Example:", {k:r[k] for k in r.keys()})
                else:
                    print("  Example:", tuple(r))
        except Exception as e:
            print("  SQL ERROR:", e)
conn.close()
