from .nl2sql import generate_sql
from .sql_tool import execute_sql
from .synthesizer import build_final_output

def answer_database_question(question):
    """
    Answers a database-only question by generating and executing SQL.
    """
    # 1. Generate the SQL query
    sql, tables = generate_sql(question)
    
    # 2. Execute the query against the Northwind database
    sql_result = execute_sql(sql)
    
    # 3. Pass the results to the synthesizer for formatting
    final_output = build_final_output(
        question=question, 
        mode="database", 
        docs_used=[], 
        tables_used=tables, 
        sql=sql, 
        sql_result=sql_result
    )
    return final_output
