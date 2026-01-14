from __future__ import annotations

from flask import Flask, jsonify, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from . import config
from .auth import require_api_key
from .ingest import ingest_bytes
from .schemas import IngestEvent
from .validation import validate_payload
from .utils import max_content_length_bytes, utc_now_iso
from .tasks import forward_event_task


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = max_content_length_bytes()

    if config.rate_limit_enabled():
        limiter = Limiter(
            key_func=get_remote_address,
            app=app,
            default_limits=[config.rate_limit_default()],
            storage_uri=config.rate_limit_storage_url(),
        )
    else:
        limiter = None

    @app.get("/health")
    @require_api_key
    def health():
        return jsonify({"ok": True, "service": "python-flask-service-0", "time": utc_now_iso()})
    
    @app.get("/crumpit")
    @require_api_key
    def dumpit():
        return jsonify({"ok": True, "service": "python-flask-service-0", "time": utc_now_iso()})

    @app.post("/ingest")
    @require_api_key
    def ingest():
        raw = None
        filename = None
        content_type = request.content_type

        if request.files and "file" in request.files:
            f = request.files["file"]
            raw = f.read()
            filename = f.filename
            content_type = f.content_type or content_type
        else:
            raw = request.get_data(cache=False)

        if raw is None or len(raw) == 0:
            return jsonify({"ok": False, "error": "No payload received."}), 400

        event = ingest_bytes(raw=raw, content_type=content_type, filename=filename)

        # Validation step (only if parse_ok and payload present)
        if event.get("parse_ok") and event.get("payload"):
            parsed = event["payload"]["data"]
            v_ok, v_err = validate_payload(parsed)
            event["validation_ok"] = v_ok
            event["validation_error"] = v_err
            if not v_ok:
                # Treat as failed ingest
                event["parse_ok"] = False
                event["parse_error"] = f"Validation failed: {v_err}"

        # If forwarding enabled, either queue async task or inline
        if config.FORWARD_ENABLED and event.get("parse_ok"):
            # Optionally include raw
            if config.FORWARD_INCLUDE_RAW:
                try:
                    event["raw"] = raw.decode("utf-8")
                except Exception:
                    event["raw"] = None
                event["raw_content_type"] = content_type

            if config.FORWARD_ASYNC:
                async_result = forward_event_task.delay(event)
                event["forward_queued"] = True
                event["forward_task_id"] = async_result.id
            else:
                # Inline forwarding
                from .forwarder import forward_event
                event["forward_results"] = forward_event(event)

        # Validate event envelope shape (Pydantic) for consistency
        validated = IngestEvent.model_validate(event).model_dump()

        status = 200 if validated.get("parse_ok") else 422
        return jsonify(validated), status

    @app.get("/tasks/<task_id>")
    @require_api_key
    def task_status(task_id: str):
        # Lazy import to avoid side effects
        from .celery_app import celery_app
        res = celery_app.AsyncResult(task_id)
        payload = {
            "task_id": task_id,
            "state": res.state,
        }
        if res.successful():
            payload["result"] = res.result
        elif res.failed():
            payload["error"] = str(res.result)
        return jsonify(payload)

    @app.get("/")
    def root():
        return jsonify(
            {
                "service": "python-flask-service-0",
                "endpoints": ["/health", "/ingest (POST)", "/tasks/<task_id> (GET)"],
            }
        )

    return app


app = create_app()
