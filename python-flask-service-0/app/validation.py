from __future__ import annotations

from typing import Any, Dict, List, Tuple

from . import config

def validate_payload(parsed: Any) -> Tuple[bool, str | None]:
    """
    Simple accept/reject rules controlled by env:
      - REQUIRED_FIELDS: comma-separated list of required keys
      - MAX_RECORDS: cap for list payloads
    """
    if not config.VALIDATION_ENABLED:
        return True, None

    req = config.REQUIRED_FIELDS
    max_records = config.MAX_RECORDS

    # List-like payloads
    if isinstance(parsed, list):
        if len(parsed) > max_records:
            return False, f"Too many records: {len(parsed)} > MAX_RECORDS({max_records})."

        # If list of dicts, enforce required fields per row
        if req and all(isinstance(x, dict) for x in parsed):
            for i, row in enumerate(parsed):
                missing = [k for k in req if k not in row or row.get(k) in (None, "")]
                if missing:
                    return False, f"Row {i} missing required fields: {missing}"
        return True, None

    # Dict/object payloads
    if isinstance(parsed, dict):
        if req:
            missing = [k for k in req if k not in parsed or parsed.get(k) in (None, "")]
            if missing:
                return False, f"Missing required fields: {missing}"
        return True, None

    # Other scalar payloads: accept unless required fields configured
    if req:
        return False, "Payload is not an object/record but REQUIRED_FIELDS is set."
    return True, None
