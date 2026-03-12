"""Orchestrator Agent — routes user input to the right agents and coordinates results."""
import json
from openai import OpenAI
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODELS
from agents import analyst, monitor, reporter

client = OpenAI(api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL)

SYSTEM_PROMPT = """You are an orchestrator for a data intelligence system. Given a user request,
decide which agents to run by calling the appropriate tools.

Available agents:
- run_analyst: answers a specific data question via SQL
- run_monitor: runs a full data quality check across all tables
- run_both: runs monitor + analyst together

Always call at least one agent. Never answer data questions yourself."""

ORCHESTRATOR_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "run_analyst",
            "description": "Run the Analyst agent to answer a specific data question.",
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {"type": "string", "description": "The data question to answer."}
                },
                "required": ["question"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_monitor",
            "description": "Run the Monitor agent to check data quality across all tables.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_both",
            "description": "Run both Monitor and Analyst agents.",
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {"type": "string", "description": "The data question for the Analyst."}
                },
                "required": ["question"],
            },
        },
    },
]


def run(user_input: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_input},
    ]

    response = client.chat.completions.create(
        model=MODELS["orchestrator"],
        messages=messages,
        tools=ORCHESTRATOR_TOOLS,
        tool_choice="auto",
    )

    msg = response.choices[0].message

    if not msg.tool_calls:
        return msg.content

    findings = {}
    for tc in msg.tool_calls:
        fn_name = tc.function.name
        fn_args = json.loads(tc.function.arguments) if tc.function.arguments else {}

        if fn_name == "run_analyst":
            print("[Orchestrator] → Analyst Agent")
            findings["analyst"] = analyst.run(fn_args["question"])

        elif fn_name == "run_monitor":
            print("[Orchestrator] → Monitor Agent")
            findings["monitor"] = monitor.run()

        elif fn_name == "run_both":
            print("[Orchestrator] → Monitor Agent + Analyst Agent")
            findings["monitor"] = monitor.run()
            findings["analyst"] = analyst.run(fn_args["question"])

    print("[Orchestrator] → Reporter Agent")
    return reporter.run(findings)
