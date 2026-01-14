from __future__ import annotations

from typing import Any, Dict, List, Union
from pydantic import BaseModel, Field

JsonLike = Union[Dict[str, Any], List[Any], str, int, float, bool, None]

class PayloadEnvelope(BaseModel):
    format: str = Field(..., description="Detected format: json|csv|xml")
    data: Any = Field(..., description="Parsed payload (shape varies by format)")

class IngestEvent(BaseModel):
    event_id: str
    received_at: str
    content_type: str | None = None
    filename: str | None = None
    format: str
    byte_length: int
    parse_ok: bool
    parse_error: str | None = None
    validation_ok: bool | None = None
    validation_error: str | None = None
    payload: PayloadEnvelope | None = None
