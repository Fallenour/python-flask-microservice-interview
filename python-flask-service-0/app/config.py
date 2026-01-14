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

# --- Auth ---
def auth_enabled() -> bool:
    return env_bool("AUTH_ENABLED", "true")

def api_key() -> str:
    return os.getenv("API_KEY", "").strip()

# --- Rate limiting ---
def rate_limit_enabled() -> bool:
    return env_bool("RATE_LIMIT_ENABLED", "true")

def rate_limit_default() -> str:
    return os.getenv("RATE_LIMIT_DEFAULT", "60 per minute")

def rate_limit_storage_url() -> str:
    # Use Redis by default if available; ok to override explicitly.
    return os.getenv("RATE_LIMIT_STORAGE_URL", redis_url())

# --- Validation ---
def validation_enabled() -> bool:
    return env_bool("VALIDATION_ENABLED", "true")

def required_fields() -> list[str]:
    return [s.strip() for s in os.getenv("REQUIRED_FIELDS", "").split(",") if s.strip()]

def max_records() -> int:
    return int(os.getenv("MAX_RECORDS", "5000"))

# --- Forwarding ---
def forward_enabled() -> bool:
    return env_bool("FORWARD_ENABLED", "false")

def forward_async() -> bool:
    return env_bool("FORWARD_ASYNC", "true")

def forward_urls() -> list[str]:
    return [u.strip() for u in os.getenv("FORWARD_URLS", "").split(",") if u.strip()]

def forward_timeout_seconds() -> int:
    return int(os.getenv("FORWARD_TIMEOUT_SECONDS", "10"))

def forward_include_raw() -> bool:
    return env_bool("FORWARD_INCLUDE_RAW", "true")

def es_index() -> str:
    return os.getenv("ES_INDEX", "ingest")

# --- Redis / Celery ---
def redis_url() -> str:
    return os.getenv("REDIS_URL", "redis://redis:6379/0")

def celery_broker_url() -> str:
    return os.getenv("CELERY_BROKER_URL", redis_url())

def celery_result_backend() -> str:
    return os.getenv("CELERY_RESULT_BACKEND", "redis://redis:6379/1")


