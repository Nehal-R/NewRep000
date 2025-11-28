import json
from agent.nl2sql import generate_sql
from agent.tools.sqlite_tool import execute_sql

# Load questions
with open("sample_questions_hybrid_eval.jsonl", encoding="utf-8") as f:
    questions = [json.loads(line) for line in f if line.strip()]

for q in questions:
    qid = q["id"]
    text = q["question"]
    sql, tables = generate_sql(text)
    print("====")
    print("ID:", qid)
    print("Question:", text)
    print("SQL:\n", sql if sql else "(no SQL generated)")
    if sql:
        try:
            res = execute_sql(sql)
            rows = res.get("rows", []) if isinstance(res, dict) else res
            print("Tables used:", tables)
            print("Row count:", len(rows))
            for r in rows[:5]:
                print("  ", r)
        except Exception as e:
            print("SQL execution error:", e)
    print()
