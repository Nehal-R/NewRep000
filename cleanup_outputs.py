import json
from pathlib import Path

IN = Path("outputs_hybrid.jsonl")
OUT = Path("outputs_hybrid_clean.jsonl")
if not IN.exists():
    print("inputs missing"); raise SystemExit(1)

seen = {}
lines = []
with IN.open("r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception:
            # keep broken lines as-is
            lines.append(line)
            continue
        lines.append(obj)
        seen[obj.get("id", f"__noid__{len(lines)}")] = obj  # last one wins

# Build deduplicated list preserving original order but taking last version
out_objs = []
added = set()
for item in lines:
    if isinstance(item, str):
        out_objs.append(item)
        continue
    id = item.get("id")
    final_obj = seen.get(id, item)
    if id in added:
        continue
    # Inject corrected sql_used_for_fix for target id if not present
    if id == "hybrid_top_category_qty_summer_1997":
        final_obj.setdefault("sql_used_for_fix", "SELECT c.CategoryName AS category, SUM(od.Quantity) AS quantity FROM \"Order Details\" od JOIN Products p ON p.ProductID = od.ProductID JOIN Categories c ON c.CategoryID = p.CategoryID JOIN Orders o ON o.OrderID = od.OrderID WHERE substr(o.OrderDate,1,7) = ''1997-06'' GROUP BY c.CategoryID, c.CategoryName ORDER BY quantity DESC LIMIT 1;")
    out_objs.append(final_obj)
    added.add(id)

with OUT.open("w", encoding="utf-8") as fout:
    for o in out_objs:
        if isinstance(o, str):
            fout.write(o + "\n")
        else:
            fout.write(json.dumps(o, ensure_ascii=False) + "\n")
print("Wrote", OUT)
