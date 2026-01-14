from __future__ import annotations

import os

def env_bool(name: str, default: str = "false") -> bool:
    return os.getenv(name, default).strip().lower() in {"1", "true", "yes", "y"}

AUTH_ENABLED = env_bool("AUTH_ENABLED", "true")
API_KEY = os.getenv("API_KEY", "")

RATE_LIMIT_ENABLED = env_bool("RATE_LIMIT_ENABLED", "true")
RATE_LIMIT_DEFAULT = os.getenv("RATE_LIMIT_DEFAULT", "60 per minute")

VALIDATION_ENABLED = env_bool("VALIDATION_ENABLED", "true")
REQUIRED_FIELDS = [s.strip() for s in os.getenv("REQUIRED_FIELDS", "").split(",") if s.strip()]
MAX_RECORDS = int(os.getenv("MAX_RECORDS", "5000"))

FORWARD_ENABLED = env_bool("FORWARD_ENABLED", "false")
FORWARD_ASYNC = env_bool("FORWARD_ASYNC", "true")
FORWARD_URLS = [u.strip() for u in os.getenv("FORWARD_URLS", "").split(",") if u.strip()]
FORWARD_TIMEOUT_SECONDS = int(os.getenv("FORWARD_TIMEOUT_SECONDS", "10"))
FORWARD_INCLUDE_RAW = env_bool("FORWARD_INCLUDE_RAW", "true")

ES_INDEX = os.getenv("ES_INDEX", "ingest")

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", REDIS_URL)
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://redis:6379/1")
