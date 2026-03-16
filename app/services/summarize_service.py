import asyncio
from pathlib import Path
from typing import Dict, Tuple, Union

from app.core.config import (
    GEMINI_MAX_CONCURRENCY,
    GEMINI_MODEL,
    GEMINI_TEMPERATURE,
    MAX_README_CHARS,
    OVERALL_PROMPT_TEMPLATE,
    PER_README_PROMPT_TEMPLATE,
)
from app.services.gemini_service import gemini_generate, gemini_ready
from app.services.log_service import write_run_log
from app.services.zip_readme_service import extract_markdown_files


def trim_text(text: str, max_chars: int) -> Tuple[str, bool]:
    if len(text) <= max_chars:
        return text, False
    return text[:max_chars], True


def _agent_name_from_path(name: str) -> str:
    path = Path(name)
    filename = path.name.lower()
    if filename.startswith("readme"):
        parent = path.parent.name
        if parent and parent != ".":
            return parent
    stem = path.stem or path.name or "agent"
    return stem


def _agent_name_from_markdown(name: str, text: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            candidate = stripped.lstrip("#").strip()
            if candidate:
                return candidate
    return _agent_name_from_path(name)


def _unique_agent_names(markdown_files: Dict[str, str]) -> Dict[str, str]:
    counts: Dict[str, int] = {}
    unique: Dict[str, str] = {}
    for name, text in markdown_files.items():
        base = _agent_name_from_markdown(name, text).strip() or "agent"
        count = counts.get(base, 0) + 1
        counts[base] = count
        unique[name] = base if count == 1 else f"{base}-{count}"
    return unique


def _build_agent_log_map(
    summaries: Dict[str, str], agent_name_map: Dict[str, str]
) -> Dict[str, str]:
    result: Dict[str, str] = {}
    for name, summary in summaries.items():
        agent_name = agent_name_map.get(name, _agent_name_from_path(name))
        result[agent_name] = summary
    return result


async def _summarize_one_readme(
    name: str,
    text: str,
    limit: int,
    model: str,
    semaphore: asyncio.Semaphore,
) -> Tuple[str, str]:
    trimmed, truncated = trim_text(text, limit)
    prompt = PER_README_PROMPT_TEMPLATE.format(name=name, content=trimmed)
    async with semaphore:
        summary = await asyncio.to_thread(gemini_generate, prompt, model, GEMINI_TEMPERATURE)
    if truncated:
        summary += "\nNote: input was truncated to fit the context window."
    return name, summary


async def summarize_zip_bytes(
    zip_bytes: bytes,
) -> Dict[str, Union[str, Dict[str, str]]]:
    markdown_files = extract_markdown_files(zip_bytes)
    if not markdown_files:
        raise ValueError("No markdown files found in the zip.")

    if not gemini_ready():
        raise RuntimeError("Gemini not configured. Set GEMINI_API_KEY in your .env file.")

    selected_model = GEMINI_MODEL
    limit = MAX_README_CHARS
    if limit <= 0:
        raise ValueError("max_readme_chars must be a positive integer.")

    agent_name_map = _unique_agent_names(markdown_files)

    max_concurrency = max(1, min(GEMINI_MAX_CONCURRENCY, len(markdown_files)))
    semaphore = asyncio.Semaphore(max_concurrency)
    tasks = [
        _summarize_one_readme(name, text, limit, selected_model, semaphore)
        for name, text in markdown_files.items()
    ]
    results = await asyncio.gather(*tasks)
    summaries: Dict[str, str] = {name: summary for name, summary in results}

    combined = "\n\n".join(
        [f"Agent: {name}\nSummary: {summary}" for name, summary in summaries.items()]
    )
    overall_prompt = OVERALL_PROMPT_TEMPLATE.format(combined=combined)
    overall_summary = await asyncio.to_thread(
        gemini_generate, overall_prompt, selected_model, GEMINI_TEMPERATURE
    )

    write_run_log(
        model=selected_model,
        temperature=GEMINI_TEMPERATURE,
        ai_agents=_build_agent_log_map(summaries, agent_name_map),
    )

    return {"per_readme": summaries, "overall": overall_summary}
