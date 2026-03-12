# Data Intelligence System

A multi-agent, multi-model data intelligence system built in Python using the OpenRouter API.

## Architecture

Four specialized agents, each using a different model via OpenRouter:

| Agent | Model | Role |
|-------|-------|------|
| Orchestrator | `meta-llama/llama-3.2-3b-instruct:free` | Routes user input, coordinates other agents |
| Monitor | `meta-llama/llama-3.1-8b-instruct` | Profiles tables, flags data quality issues |
| Analyst | `stepfun/step-3.5-flash:free` | Answers NL questions by writing + running SQL |
| Reporter | `z-ai/glm-4.5-air:free` | Formats findings into readable output |

Flow: `main.py` → `orchestrator` → `monitor` and/or `analyst` → `reporter`

## Project Structure

```
agents/         One file per agent. Each agent manages its own message loop.
tools/          Shared tools used by agents. database.py is the only tool module.
db/             seed.py creates and populates the SQLite database.
config.py       API key, DB path, model assignments.
main.py         Interactive CLI entry point.
```

## Key Conventions

- **Tool calling loop**: Analyst and Monitor agents loop up to N iterations processing tool calls until the model returns a plain text response (no tool calls). Do not break this pattern.
- **Tool definitions live in `tools/database.py`**: `DB_TOOLS` (OpenAI function-calling format) and `TOOL_MAP` (name → Python function). Add new tools in both places.
- **Agents are stateless**: No state is shared between agent calls. The Orchestrator passes context explicitly via the `findings` dict to the Reporter.
- **`config.py` is the single source of truth** for model names and DB path. Do not hardcode these elsewhere.

## Planned Migrations (not yet implemented)

- **SQLite → Snowflake**: Swap is isolated to `tools/database.py`. The three functions (`get_schema`, `execute_query`, `profile_table`) are the only things that need to change.
- **Terminal → Slack/email**: Swap is isolated to `agents/reporter.py`. The `run()` function currently returns a string; delivery logic goes here.
- **Manual trigger → scheduled**: Add a scheduler (e.g. APScheduler or cron) that calls `monitor.run()` on an interval.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env          # add OPENROUTER_API_KEY
python db/seed.py             # create sample SQLite database
python main.py                # start interactive CLI
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `OPENROUTER_API_KEY` | OpenRouter API key |

## Sample Database

Seeded by `db/seed.py`. Three tables:

- `customers` — 100 rows, ~10% null emails, ~17% null country
- `products` — 20 rows, categories: Electronics / Clothing / Food / Books
- `orders` — 300 rows, ~5% null totals, statuses: completed / pending / refunded
