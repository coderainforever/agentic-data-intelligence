"""Monitor Agent — profiles tables and flags data quality issues."""
import json
from openai import OpenAI
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODELS
from tools.database import DB_TOOLS, TOOL_MAP, get_schema

client = OpenAI(api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL)

SYSTEM_PROMPT = """You are a data quality monitor agent. Your job is to:
1. Get the database schema to find all tables
2. Profile each table using the profile_table tool
3. Flag any issues: high null rates (>10%), suspicious row counts, or anomalies
4. Return a structured list of findings — one per issue found

Be thorough. Check every table. Format findings as a clear bullet list."""


def run() -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "Run a full data quality check on all tables."},
    ]

    for _ in range(10):
        response = client.chat.completions.create(
            model=MODELS["monitor"],
            messages=messages,
            tools=DB_TOOLS,
            tool_choice="auto",
        )

        msg = response.choices[0].message

        if not msg.tool_calls:
            return msg.content

        messages.append(msg)
        for tc in msg.tool_calls:
            fn_name = tc.function.name
            fn_args = json.loads(tc.function.arguments)
            try:
                result = TOOL_MAP[fn_name](**fn_args)
            except Exception as e:
                result = json.dumps({"error": str(e)})
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": result,
            })

    return "Monitor agent hit iteration limit without a final answer."
