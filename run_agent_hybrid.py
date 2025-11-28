#!/usr/bin/env python3
import json
import sys
from pathlib import Path

from agent.router import route_question
from agent.rag.retrieval import retrieval_tool
from agent.nl2sql import generate_sql
from agent.tools.sqlite_tool import execute_sql
from agent.synthesizer import build_final_output

def process_record(rec):
    q = rec.get("question","")
    fmt = rec.get("format_hint", "")
    # 1) Try NL->SQL first (strong preference for numeric / KPI questions)
    sql, tables = generate_sql(q)
    docs = []
    sql_result = {}
    mode = "unknown"

    if sql:
        mode = "database" if fmt in ("int","float","list") or "list" in fmt or "product" in fmt or "revenue" in q.lower() else "hybrid"
        try:
            sql_result = execute_sql(sql)
        except Exception as e:
            sql_result = {"error": str(e)}
    else:
        # 2) Fall back to DSPy/heuristic router
        mode = route_question(q)
        if mode in ("policy","hybrid"):
            docs = retrieval_tool(q)
        if mode in ("database","hybrid"):
            sql, tables = generate_sql(q)
            if sql:
                try:
                    sql_result = execute_sql(sql)
                except Exception as e:
                    sql_result = {"error": str(e)}

    final = build_final_output(
        question=q,
        mode=mode,
        docs_used=docs,
        tables_used=set(tables) if isinstance(tables, (list, set)) else set(),
        sql=sql or "",
        sql_result=sql_result or {},
        format_hint=fmt
    )
    # Keep id if present
    if "id" in rec:
        final["id"] = rec["id"]
    return final

def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--batch", required=False)
    p.add_argument("--out", required=False)
    args = p.parse_args()

    if args.batch:
        out_path = args.out or "outputs_hybrid.jsonl"
        with open(args.batch, encoding="utf-8-sig") as f_in, open(out_path, "w", encoding="utf-8") as f_out:
            for line in f_in:
                if not line.strip():
                    continue
                rec = json.loads(line)
                out = process_record(rec)
                f_out.write(json.dumps(out, ensure_ascii=False) + "\n")
        print("Wrote:", out_path)
    else:
        # interactive fallback (single question)
        while True:
            q = input("Q> ").strip()
            if not q or q.lower() in ("quit","exit"):
                break
            rec = {"question": q, "format_hint": ""}
            out = process_record(rec)
            print(json.dumps(out, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
