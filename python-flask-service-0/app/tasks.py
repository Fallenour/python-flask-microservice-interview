from __future__ import annotations

from typing import Any, Dict

from .celery_app import celery_app
from .forwarder import forward_event

@celery_app.task(name="tasks.forward_event")
def forward_event_task(event: Dict[str, Any]) -> Dict[str, Any]:
    results = forward_event(event)
    return {"ok": True, "results": results}
