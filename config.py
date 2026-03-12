import os
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

DB_PATH = "db/sample.db"

MODELS = {
    "orchestrator": "anthropic/claude-opus-4-6",
    "monitor":      "meta-llama/llama-3.1-8b-instruct",
    "analyst":      "stepfun/step-3.5-flash:free",
    "reporter":     "z-ai/glm-4.5-air:free",
}
