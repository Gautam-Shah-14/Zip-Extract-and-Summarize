# Zip Markdown Summarizer (Gemini)

Upload a zip of AI-agent markdown files and get concise summaries powered by the Gemini API. The service returns per-file summaries plus an overall synthesis, and writes a JSON log file for each run.

**Requirements**
- Python 3.9+
- A Gemini API key

**Install**
```bash
pip install -r requirements.txt
```

**Configure**
Create a `.env` file with your Gemini key:
```env
GEMINI_API_KEY=your_key_here
```

Optional settings:
```env
GEMINI_API_BASE=https://generativelanguage.googleapis.com/v1beta
GEMINI_MAX_CONCURRENCY=4
LOGS_DIR=logs
LOGS_PREFIX=gemini_response
```

**Run**
```bash
uvicorn main:app --reload
```

**Summarize a Zip**
```bash
curl -X POST "http://127.0.0.1:8000/summaries/zip" ^
  -F "file=@skills.zip"
```

Response shape:
```json
{
  "per_readme": {
    "path/to/file.md": "summary text"
  },
  "overall": "overall summary text"
}
```

**Logs**
- Each request writes a JSON log file like `logs/gemini_response_YYYYMMDD_HHMMSS.json`.
- The log format is:
```json
{
  "timestamp": "2026-03-16T09:25:01+00:00",
  "model": "gemini-flash-lite-latest",
  "temperature": 0.2,
  "ai_agents": {
    "AgentName1": "summary text",
    "AgentName2": "summary text"
  }
}
```
- Agent names are derived from the first markdown heading (`# ...`) when available.

Fetch all logs:
```bash
curl http://127.0.0.1:8000/logs
```

**Fixed Defaults**
- Model: `gemini-flash-lite-latest`
- Max chars per markdown file: `10000`
