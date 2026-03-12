# Data Intelligence System

A multi-agent, multi-model data intelligence system that monitors data quality and answers natural language questions about your data using SQL.

## Overview

Four specialized AI agents collaborate to analyze your database:

```
User Input
    │
    ▼
Orchestrator  ──→  Monitor Agent   (data quality checks)
              ──→  Analyst Agent   (NL → SQL → answer)
                        │
                        ▼
                  Reporter Agent   (formats final output)
```

Each agent runs a different model via [OpenRouter](https://openrouter.ai), so you can mix Claude, Llama, Gemini, and others in a single pipeline.

## Features

- **Natural language querying** — ask questions in plain English, the Analyst writes and runs the SQL
- **Automated data quality monitoring** — detects null rates, anomalies, and schema issues across all tables
- **Multi-model** — each agent uses the best model for its task
- **Extensible** — designed to swap SQLite → Snowflake and terminal → Slack/email with minimal changes

## Agents & Models

| Agent | Model | Role |
|-------|-------|------|
| Orchestrator | `meta-llama/llama-3.2-3b-instruct:free` | Routes requests, coordinates agents |
| Monitor | `meta-llama/llama-3.1-8b-instruct` | Profiles tables, flags data quality issues |
| Analyst | `stepfun/step-3.5-flash:free` | Answers questions via iterative SQL |
| Reporter | `z-ai/glm-4.5-air:free` | Formats findings into clean output |

## Setup

**1. Install dependencies**
```bash
pip install -r requirements.txt
```

**2. Configure environment**
```bash
cp .env.example .env
```
Add your OpenRouter API key to `.env`:
```
OPENROUTER_API_KEY=your-key-here
```

**3. Seed the sample database**
```bash
python db/seed.py
```

**4. Run**
```bash
python main.py
```

## Usage

```
=== Data Intelligence System ===
Commands: 'monitor', a question, or 'quit'

You: monitor
You: What are the top 5 customers by total order value?
You: Check data quality and show me revenue by country
```

| Input type | What happens |
|------------|--------------|
| `"monitor"` | Monitor + Reporter run |
| A question | Analyst + Reporter run |
| Both concerns | Monitor + Analyst + Reporter run in parallel |

## Project Structure

```
data-intelligence/
├── agents/
│   ├── orchestrator.py   # Routes input, coordinates agents
│   ├── analyst.py        # NL → SQL → answer (iterative loop)
│   ├── monitor.py        # Profiles tables, flags issues
│   └── reporter.py       # Formats output for terminal
├── tools/
│   └── database.py       # SQL tools shared by agents
├── db/
│   └── seed.py           # Creates and seeds sample SQLite database
├── config.py             # Models, API key, DB path
├── main.py               # Interactive CLI
└── requirements.txt
```

## Roadmap

- [ ] Snowflake connector (swap in `tools/database.py`)
- [ ] Slack / email delivery (swap in `agents/reporter.py`)
- [ ] Scheduled monitoring (cron / APScheduler)
- [ ] Web UI
