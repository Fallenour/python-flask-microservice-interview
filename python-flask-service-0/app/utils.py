from __future__ import annotations

import os
import uuid
from datetime import datetime, timezone


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_event_id() -> str:
    return str(uuid.uuid4())


def max_content_length_bytes() -> int:
    mb = int(os.getenv("MAX_CONTENT_LENGTH_MB", "25"))
    return mb * 1024 * 1024


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def write_bytes(path: str, data: bytes) -> None:
    with open(path, "wb") as f:
        f.write(data)


def write_text(path: str, data: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(data)


def guess_format(content_type: str | None, filename: str | None) -> str:
    ct = (content_type or "").lower()
    fn = (filename or "").lower()

    if "json" in ct or fn.endswith(".json"):
        return "json"
    if "xml" in ct or fn.endswith(".xml"):
        return "xml"
    if "csv" in ct or fn.endswith(".csv") or "text/plain" in ct:
        return "csv"
    return "unknown"
