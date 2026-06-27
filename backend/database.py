import sqlite3
import os

def get_db_connection():
    base_dir = os.path.dirname(__file__)
    default_path = os.path.abspath(os.path.join(base_dir, "..", "nl_sql.db"))
    db_path = os.getenv("DATABASE_URL", default_path)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def execute_query(query: str, params: tuple = ()):
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            if cursor.description is None:
                return {"columns": [], "rows": [], "error": None}
            columns = [col[0] for col in cursor.description]
            rows = [dict(row) for row in cursor.fetchall()]
            return {"columns": columns, "rows": rows, "error": None}
    except sqlite3.OperationalError as e:
        msg = str(e)
        if "no such table" in msg:
            table_name = msg.split(":")[-1].strip() if ":" in msg else "specified"
            return {"columns": [], "rows": [], "error": f"Database error: Table '{table_name}' does not exist."}
        return {"columns": [], "rows": [], "error": f"Database query error: {msg}"}
    except Exception as e:
        return {"columns": [], "rows": [], "error": f"Execution error: {str(e)}"}

def get_db_schema():
    schema = {}
    query = "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"
    res = execute_query(query)
    if res["error"]:
        return schema
    for row in res["rows"]:
        table_name = row["name"]
        col_query = f"PRAGMA table_info({table_name});"
        col_res = execute_query(col_query)
        if not col_res["error"]:
            schema[table_name] = [
                {"name": c["name"], "type": c["type"], "pk": bool(c["pk"])}
                for c in col_res["rows"]
            ]
    return schema

def get_schema_for_prompt():
    schema = get_db_schema()
    prompt_parts = []
    for table, cols in schema.items():
        cols_str = ", ".join([f"{c['name']} ({c['type']})" for c in cols])
        prompt_parts.append(f"Table: {table}\nColumns: {cols_str}")
    return "\n\n".join(prompt_parts)
