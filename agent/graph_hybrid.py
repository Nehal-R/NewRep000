"""
LangGraph-based hybrid agent for the Retail Analytics Copilot.

This wraps the same core logic you already built (router, retriever,
NL2SQL, executor, synthesizer) into a StateGraph with:

1. router_node
2. retriever_node
3. planner_node
4. nl2sql_node
5. executor_node
6. synthesizer_node
7. repair_node (simple repair loop)
8. console_checkpointer (prints state steps)

For simplicity, this file RE-USES your existing functions:
- route_question         from agent.router
- retrieval_tool         from agent.rag.retrieval
- generate_sql           from agent.nl2sql
- execute_sql            from agent.tools.sqlite_tool
- build_final_output     from agent.synthesizer
"""

from typing import TypedDict, List, Any, Dict, Optional, Set

from langgraph.graph import StateGraph, END

from .router import route_question
from .rag.retrieval import retrieval_tool
from .nl2sql import generate_sql
from .tools.sqlite_tool import execute_sql
from .synthesizer import build_final_output


# ---------- 1. State definition ----------

class AgentState(TypedDict, total=False):
    question: str
    format_hint: str

    mode: str                      # policy / database / hybrid / unknown
    docs_used: List[Dict[str, Any]]
    tables_used: Set[str]
    sql: str
    sql_result: Dict[str, Any]

    attempts: int                  # repair attempts
    error: Optional[str]
    final_output: Optional[Dict[str, Any]]


# ---------- 2. Node implementations ----------

def router_node(state: AgentState) -> AgentState:
    """Decide which tools to use."""
    mode = route_question(state["question"])
    state["mode"] = mode
    print(f"[router_node] mode={mode}")
    return state


def retriever_node(state: AgentState) -> AgentState:
    """Run document retrieval for policy/hybrid questions."""
    mode = state.get("mode", "unknown")
    if mode in ("policy", "hybrid"):
        docs = retrieval_tool(state["question"])
        state["docs_used"] = docs
        print(f"[retriever_node] retrieved {len(docs)} chunks")
    else:
        state["docs_used"] = []
        print("[retriever_node] skipped (mode not policy/hybrid)")
    return state


def planner_node(state: AgentState) -> AgentState:
    """
    Lightweight planner: at this level we only log that planning happened.
    Your more detailed planning for dates/categories/KPIs already lives
    inside generate_sql / synthesizer.
    """
    print("[planner_node] planning done (lightweight)")
    return state


def nl2sql_node(state: AgentState) -> AgentState:
    """Generate SQL for database/hybrid modes."""
    mode = state.get("mode", "unknown")
    if mode in ("database", "hybrid"):
        sql, tables = generate_sql(state["question"])
        state["sql"] = sql
        state["tables_used"] = tables
        print(f"[nl2sql_node] generated SQL over tables={tables}")
    else:
        state["sql"] = ""
        state["tables_used"] = set()
        print("[nl2sql_node] skipped (mode not database/hybrid)")
    return state


def executor_node(state: AgentState) -> AgentState:
    """Actually run the SQL (if any)."""
    sql = state.get("sql", "")
    if sql:
        try:
            result = execute_sql(sql)
            state["sql_result"] = result
            state["error"] = None
            print(f"[executor_node] rows={len(result.get('rows', []))}")
        except Exception as e:
            state["sql_result"] = {}
            state["error"] = str(e)
            print(f"[executor_node] ERROR: {e}")
    else:
        state["sql_result"] = {}
        state["error"] = None
        print("[executor_node] no SQL to execute")
    return state


def synthesizer_node(state: AgentState) -> AgentState:
    """
    Call your synthesizer to produce the final_output dict
    (matching format_hint, with citations).
    """
    final = build_final_output(
        question=state["question"],
        mode=state.get("mode", "unknown"),
        docs_used=state.get("docs_used", []),
        tables_used=state.get("tables_used", set()),
        sql=state.get("sql", ""),
        sql_result=state.get("sql_result", {}),
        format_hint=state.get("format_hint"),
    )
    state["final_output"] = final
    print("[synthesizer_node] final_output produced")
    return state


def repair_node(state: AgentState) -> AgentState:
    """
    Simple repair loop:
    - If there was a SQL error, we try once more with a simplified SQL.
    - Or if synthesizer produced no final_answer, we bump attempts so
      the loop terminates.
    """
    attempts = state.get("attempts", 0)
    if attempts >= 2:
        print("[repair_node] max attempts reached, giving up.")
        return state

    error = state.get("error")
    final_output = state.get("final_output")

    needs_repair = False

    if error:
        needs_repair = True
        print(f"[repair_node] repairing due to SQL error: {error}")
    elif not final_output or final_output.get("final_answer") is None:
        needs_repair = True
        print("[repair_node] repairing due to empty final_answer")

    if not needs_repair:
        print("[repair_node] no repair needed.")
        return state

    # Naive repair: re-generate SQL with a "simple" flag, if your generate_sql supports it.
    # Otherwise just call generate_sql again as a fallback.
    sql, tables = generate_sql(state["question"], simple=True) if "simple" in generate_sql.__code__.co_varnames else generate_sql(state["question"])
    state["sql"] = sql
    state["tables_used"] = tables
    state["attempts"] = attempts + 1
    print(f"[repair_node] attempt={state['attempts']} new SQL generated")
    return state


def console_checkpointer(state: AgentState) -> AgentState:
    """
    Minimal "checkpointer": just logs state keys to console so you have
    a replayable trace for debugging.
    """
    print(f"[checkpointer] keys={list(state.keys())}")
    return state


# ---------- 3. Build the StateGraph ----------

def build_hybrid_graph():
    workflow = StateGraph(AgentState)

    # Nodes
    workflow.add_node("router", router_node)
    workflow.add_node("retriever", retriever_node)
    workflow.add_node("planner", planner_node)
    workflow.add_node("nl2sql", nl2sql_node)
    workflow.add_node("executor", executor_node)
    workflow.add_node("synthesizer", synthesizer_node)
    workflow.add_node("repair", repair_node)
    workflow.add_node("checkpointer", console_checkpointer)

    # Entry
    workflow.set_entry_point("router")

    # Edges (simple linear graph + repair loop)
    workflow.add_edge("router", "retriever")
workflow.add_edge("retriever", "nl2sql")
    workflow.add_edge("retriever", "planner")
    workflow.add_edge("planner", "nl2sql")
    workflow.add_edge("nl2sql", "executor")
    workflow.add_edge("executor", "synthesizer")
    workflow.add_edge("synthesizer", "checkpointer")

    # After checkpointer, decide whether to repair or end
    def should_repair(state: AgentState) -> str:
        attempts = state.get("attempts", 0)
        if attempts >= 2:
            return END
        if state.get("error") or not (state.get("final_output") or {}).get("final_answer"):
            return "repair"
        return END

    workflow.add_conditional_edges(
        "checkpointer",
        condition=should_repair,
        path_map={
            "repair": "repair",
            END: END,
        },
    )

    # After repair, go back to executor
    workflow.add_edge("repair", "executor")

    app = workflow.compile()
    return app


# ---------- 4. Convenience helper ----------

def run_graph_once(question: str, format_hint: str | None = None) -> AgentState:
    """Small helper to run the graph for a single question."""
    app = build_hybrid_graph()
    initial_state: AgentState = {
        "question": question,
        "format_hint": format_hint or "",
        "attempts": 0,
    }
    final_state = app.invoke(initial_state)
    return final_state


if __name__ == "__main__":
    out = run_graph_once("How many days can I return unopened beverages?", "int")
    print("Final state:", out.get("final_output"))
