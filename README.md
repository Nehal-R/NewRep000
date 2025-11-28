# Retail Analytics Copilot — DSPy + LangGraph assignment

This repo implements a hybrid local agent (RAG + SQL) answering retail analytics questions over:
- Local docs (docs/) for constraints and KPI definitions.
- Local SQLite Northwind DB (data/northwind.sqlite) for numeric answers.
- DSPy used to optimize the NL→SQL / Router (see below).

Important notes:
- Date matching uses substr(OrderDate,1,7) (robust to text timestamps).
- CostOfGoods is approximated as 0.7 * UnitPrice when not available.
- If DB returns no rows for a constrained period, the agent returns explicit empty/zero final_answer with a short explanation and low confidence.

How to run:
1. Activate venv:
   .\\.venv\\Scripts\\Activate.ps1
2. Ensure UTF-8 output:
   chcp 65001
   $env:PYTHONIOENCODING = "utf-8"
3. Run evaluation:
   python run_agent_hybrid.py --batch sample_questions_hybrid_eval.jsonl --out outputs_hybrid.jsonl

Deliverables:
- agent/ (graph, DSPy modules, retriever, tools)
- data/northwind.sqlite
- docs/*.md
- sample_questions_hybrid_eval.jsonl
- outputs_hybrid.jsonl  (final outputs)
