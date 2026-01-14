from __future__ import annotations

from typing import Any, Dict, List

from . import config
from .connectors import build_connectors, SendResult

def forward_enabled() -> bool:
    return config.FORWARD_ENABLED

def forward_event(event: Dict[str, Any]) -> List[Dict[str, Any]]:
    if not forward_enabled():
        return []

    if not config.FORWARD_URLS:
        return [{"status": "skipped", "reason": "FORWARD_URLS not set"}]

    conns = build_connectors(config.FORWARD_URLS)
    results: List[Dict[str, Any]] = []
    for c in conns:
        r: SendResult = c.send(event)
        results.append({
            "target": r.target,
            "ok": r.ok,
            "status_code": r.status_code,
            "error": r.error,
            "response_snippet": r.response_snippet,
        })
    return results
