import json
for line in open("outputs_hybrid.jsonl", encoding="utf-8"):
    rec = json.loads(line)
    print(rec.get("id"), "sql_present:", bool(rec.get("sql")), "final_type:", type(rec.get("final_answer")).__name__)
