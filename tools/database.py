"""Database tools used by agents. Swap SQLite for Snowflake here later."""
import sqlite3
import json
from config import DB_PATH


def get_schema() -> str:
    """Returns all table schemas as a string."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cur.fetchall()]

    schema_parts = []
    for table in tables:
        cur.execute(f"PRAGMA table_info({table})")
        cols = cur.fetchall()
        col_defs = ", ".join(f"{c[1]} {c[2]}" for c in cols)
        schema_parts.append(f"{table}({col_defs})")

    conn.close()
    return "\n".join(schema_parts)


def execute_query(sql: str) -> str:
    """Runs a SELECT query and returns results as a JSON string."""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(sql)
        rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return json.dumps(rows[:100])  # cap at 100 rows
    except Exception as e:
        return json.dumps({"error": str(e)})


def profile_all_tables() -> str:
    """Returns profiling stats for all tables in the database."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cur.fetchall()]
    conn.close()
    return json.dumps([json.loads(profile_table(t)) for t in tables], indent=2)


def profile_table(table_name: str) -> str:
    """Returns basic profiling stats for a table."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute(f"SELECT COUNT(*) FROM {table_name}")
    row_count = cur.fetchone()[0]

    cur.execute(f"PRAGMA table_info({table_name})")
    columns = cur.fetchall()

    stats = {"table": table_name, "row_count": row_count, "columns": {}}
    for col in columns:
        col_name = col[1]
        cur.execute(f"SELECT COUNT(*) FROM {table_name} WHERE {col_name} IS NULL")
        null_count = cur.fetchone()[0]
        stats["columns"][col_name] = {
            "null_count": null_count,
            "null_pct": round(null_count / row_count * 100, 1) if row_count else 0,
        }

    conn.close()
    return json.dumps(stats, indent=2)


# Tool definitions for OpenRouter function calling
DB_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "execute_query",
            "description": "Execute a SQL SELECT query against the database and return results.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sql": {"type": "string", "description": "The SQL SELECT query to run."}
                },
                "required": ["sql"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_schema",
            "description": "Get the schema of all tables in the database.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "profile_table",
            "description": "Get row count and null statistics for a specific table.",
            "parameters": {
                "type": "object",
                "properties": {
                    "table_name": {"type": "string", "description": "Name of the table to profile."}
                },
                "required": ["table_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "profile_all_tables",
            "description": "Get row count and null statistics for all tables in the database.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]

TOOL_MAP = {
    "execute_query": execute_query,
    "get_schema": lambda: get_schema(),
    "profile_table": profile_table,
    "profile_all_tables": lambda: profile_all_tables(),
}
