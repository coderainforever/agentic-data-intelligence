"""Analyst Agent — answers natural language questions by writing and running SQL."""
import json
from openai import OpenAI
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODELS
from tools.database import DB_TOOLS, TOOL_MAP, get_schema

client = OpenAI(api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL)

SYSTEM_PROMPT = """You are a data analyst agent. You answer questions about a database by writing
and executing SQL queries. Always fetch the schema first if you don't know the table structure.
Think step by step. If a query fails, fix it and retry. Return clear, concise answers."""


def run(question: str) -> str:
    schema = get_schema()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"Database schema:\n{schema}\n\nQuestion: {question}",
        },
    ]

    for _ in range(6):  # max 6 iterations to prevent infinite loops
        response = client.chat.completions.create(
            model=MODELS["analyst"],
            messages=messages,
            tools=DB_TOOLS,
            tool_choice="auto",
        )

        msg = response.choices[0].message

        # No tool call — agent has a final answer
        if not msg.tool_calls:
            return msg.content

        # Process tool calls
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

    return "Analyst agent hit iteration limit without a final answer."
