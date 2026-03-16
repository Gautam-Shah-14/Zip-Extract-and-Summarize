import os

from dotenv import load_dotenv

load_dotenv()

GEMINI_API_BASE = os.getenv("GEMINI_API_BASE", "https://generativelanguage.googleapis.com/v1beta")
GEMINI_MODEL = "gemini-flash-lite-latest"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_TEMPERATURE = 0.2

MAX_README_CHARS = 10000
GEMINI_MAX_CONCURRENCY = int(os.getenv("GEMINI_MAX_CONCURRENCY", "4"))
LOGS_DIR = os.getenv("LOGS_DIR", "logs")
LOGS_PREFIX = os.getenv("LOGS_PREFIX", "gemini_response")

SYSTEM_PROMPT = (
    "You are a concise technical summarizer. "
    "Summarize markdown files for AI agents in plain, clear English."
)

PER_README_PROMPT_TEMPLATE = (
    "Markdown file: {name}\n"
    "Provide a concise summary in 4 to 6 short sentences. "
    "Cover the agent purpose, inputs, outputs, and usage. "
    "Do not use bullet points.\n\n"
    "{content}\n"
)

OVERALL_PROMPT_TEMPLATE = (
    "You will receive summaries of multiple AI agents. "
    "Write an overall summary in 2 short paragraphs, then provide a compact "
    "markdown table with columns: Agent, Focus, Key Inputs, Outputs. "
    "Do not use bullet points.\n\n"
    "{combined}\n"
)
