import json
from pathlib import Path
p = Path("outputs_hybrid.jsonl")
if not p.exists():
    print("missing outputs_hybrid.jsonl"); raise SystemExit(1)
lines = p.read_text(encoding="utf-8").splitlines()
out=[]
for L in lines:
    try:
        o=json.loads(L)
    except:
        out.append(L); continue
    s=o.get("sql_used_for_fix")
    if isinstance(s,str) and "''1997-06''" in s:
        o["sql_used_for_fix"]=s.replace("''1997-06''","'1997-06'")
    out.append(json.dumps(o,ensure_ascii=False))
p.write_text("\n".join(out),encoding="utf-8")
print("fixed sql_used_for_fix quoting")
