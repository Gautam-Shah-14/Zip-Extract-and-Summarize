import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.core.config import LOGS_DIR, LOGS_PREFIX

_lock = threading.RLock()


def _next_log_path(timestamp: str) -> Path:
    base_dir = Path(LOGS_DIR)
    base_dir.mkdir(parents=True, exist_ok=True)
    candidate = base_dir / f"{LOGS_PREFIX}_{timestamp}.json"
    if not candidate.exists():
        return candidate
    index = 1
    while True:
        alt = base_dir / f"{LOGS_PREFIX}_{timestamp}_{index}.json"
        if not alt.exists():
            return alt
        index += 1


def write_run_log(
    *,
    model: str,
    temperature: float,
    ai_agents: Dict[str, str],
    timestamp: Optional[datetime] = None,
) -> Dict[str, Any]:
    when = timestamp or datetime.now(timezone.utc)
    ts_compact = when.strftime("%Y%m%d_%H%M%S")
    payload: Dict[str, Any] = {
        "timestamp": when.isoformat(),
        "model": model,
        "temperature": temperature,
        "ai_agents": ai_agents,
    }
    with _lock:
        path = _next_log_path(ts_compact)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    payload["file"] = path.name
    return payload


def read_logs() -> List[Dict[str, Any]]:
    base_dir = Path(LOGS_DIR)
    if not base_dir.exists():
        return []
    logs: List[Dict[str, Any]] = []
    pattern = f"{LOGS_PREFIX}_*.json"
    for path in sorted(base_dir.glob(pattern)):
        try:
            content = path.read_text(encoding="utf-8").strip()
            if not content:
                continue
            data = json.loads(content)
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict):
            data.setdefault("file", path.name)
            logs.append(data)
    return logs
