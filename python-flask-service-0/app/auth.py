from __future__ import annotations

from functools import wraps
from flask import request, jsonify

from . import config

def _extract_key() -> str | None:
    api_key = request.headers.get("X-API-Key")
    if api_key:
        return api_key.strip()

    auth = request.headers.get("Authorization", "")
    if auth.lower().startswith("bearer "):
        return auth.split(" ", 1)[1].strip() or None

    return None

def require_api_key(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not config.auth_enabled():
            return fn(*args, **kwargs)


        expected = config.api_key()
        got = _extract_key()

        if not expected:
            return jsonify({"ok": False, "error": "Server misconfigured: API_KEY not set."}), 500
        if not got or got != expected:
            return jsonify({"ok": False, "error": "Unauthorized"}), 401

        return fn(*args, **kwargs)
    return wrapper
