import os
from dotenv import load_dotenv

load_dotenv()

os.environ.setdefault("LANGCHAIN_TRACING_V2", "true")
os.environ.setdefault("LANGCHAIN_PROJECT", "document-review-hitl")

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
LANGCHAIN_API_KEY = os.environ.get("LANGCHAIN_API_KEY")
MODEL_NAME = "claude-sonnet-4-20250514"
