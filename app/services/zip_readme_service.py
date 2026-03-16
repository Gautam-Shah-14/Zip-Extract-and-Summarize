import io
import zipfile
from pathlib import Path
from typing import Dict


def is_markdown(name: str) -> bool:
    base = Path(name).name.lower()
    if base.startswith("readme"):
        return True
    return base.endswith(".md") or base.endswith(".markdown")


def decode_text(raw: bytes) -> str:
    for enc in ("utf-8", "utf-16", "latin-1"):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode("utf-8", errors="replace")


def extract_markdown_files(zip_bytes: bytes) -> Dict[str, str]:
    markdown_files: Dict[str, str] = {}
    try:
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                if not is_markdown(info.filename):
                    continue
                raw = zf.read(info.filename)
                text = decode_text(raw).strip()
                if text:
                    markdown_files[info.filename] = text
    except zipfile.BadZipFile as exc:
        raise ValueError("Uploaded file is not a valid zip archive.") from exc

    return markdown_files
