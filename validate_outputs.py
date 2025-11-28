import json
from decimal import Decimal

def matches_format(answer, hint):
    if hint == "int":
        return isinstance(answer, int)
    if hint == "float":
        return isinstance(answer, float) or isinstance(answer, int)
    if hint.startswith("{") and ":" in hint:
        return isinstance(answer, dict)
    if hint.startswith("list"):
        return isinstance(answer, list)
    return True

# load maps
with open("sample_questions_hybrid_eval.jsonl", encoding="utf-8") as f:
    qs = {json.loads(line)["id"]: json.loads(line) for line in f if line.strip()}

with open("outputs_hybrid.jsonl", encoding="utf-8-sig") as f:
    outs = [json.loads(line) for line in f if line.strip()]

ok = True
for out in outs:
    qid = out.get("id")
    hint = qs.get(qid, {}).get("format_hint", "")
    ans = out.get("final_answer")
    sql = out.get("sql","")
    good = matches_format(ans, hint)
    print("---")
    print("id:", qid)
    print("format_hint:", hint)
    print("final_answer (type):", type(ans).__name__, "value sample:", (ans if isinstance(ans,(int,float,str,dict,list)) else str(ans)[:200]))
    print("sql present:", bool(sql))
    if not good:
        print(">>> MISMATCH: answer does not match expected format_hint.")
        ok = False
print("---")
print("Overall format_ok:", ok)
