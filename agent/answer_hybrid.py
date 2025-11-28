from .router import route_question
from .retrieval import retrieval_tool
from .nl2sql import generate_sql
from .sql_tool import execute_sql
from .synthesizer import build_final_output

def answer_hybrid_question(question):
    """
    The full agent logic: routes, decides on tools, and synthesizes the answer.
    """
    # 1. Route the question to determine the mode: policy, database, or hybrid
    mode = route_question(question)
    
    # Default variables
    docs_found = []
    sql = ""
    tables_used = set()
    sql_result = {}
    
    # 2. Execute tools based on mode
    if mode == "policy":
        # Only run Retrieval for policy
        docs_found = retrieval_tool(question)
    
    elif mode == "database":
        # Only run NL2SQL for database
        sql, tables_used = generate_sql(question)
        sql_result = execute_sql(sql)
        
    elif mode == "hybrid":
        # Run BOTH Retrieval and NL2SQL for hybrid
        docs_found = retrieval_tool(question)
        sql, tables_used = generate_sql(question)
        sql_result = execute_sql(sql)

    # 3. Synthesize the final answer using the results and the determined mode
    final_output = build_final_output(
        question=question, 
        mode=mode, 
        docs_used=docs_found, 
        tables_used=tables_used, 
        sql=sql, 
        sql_result=sql_result
    )
    return final_output
