"""Reporter Agent — formats findings into a clean terminal report.
Swap terminal output for Slack/email here later.
"""
from openai import OpenAI
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODELS

client = OpenAI(api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL)

SYSTEM_PROMPT = """You are a reporting agent. You receive raw findings from other agents and
format them into a clean, readable report for a terminal. Use clear sections, bullet points,
and highlight critical issues. Be concise — no fluff."""


def run(findings: dict) -> str:
    content = "\n\n".join(
        f"## {source.upper()}\n{text}" for source, text in findings.items()
    )

    response = client.chat.completions.create(
        model=MODELS["reporter"],
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Format this into a report:\n\n{content}"},
        ],
    )

    return response.choices[0].message.content
