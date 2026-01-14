# python-flask-service-0 (v3)

A reusable Python Flask microservice for ingesting CSV/JSON/XML via REST, validating payloads, and forwarding them to other systems reliably.

This bundle includes **all four upgrades**:
1) API key auth + rate limiting
2) Pydantic validation + accept/reject rules
3) Async forwarding via Celery + Redis (with a dedicated **worker** service)
4) Pluggable destination connectors (REST, Elasticsearch Bulk NDJSON, S3)

---

## Quick start

```bash
cp .env.example .env
docker compose up --build
```

Services:
- API: `http://localhost:8080`
- Redis: `localhost:6379`
- Worker: runs Celery tasks (forwarding) continuously

> If `FORWARD_ASYNC=true`, forwarding happens in the **worker** container. If the worker is not running, tasks will queue but not execute.

---

## Security: API key authentication

Enabled by default via `.env`:

- `AUTH_ENABLED=true`
- `API_KEY=change-me-please`

Send either header:

- `X-API-Key: <API_KEY>`
- `Authorization: Bearer <API_KEY>`

Example:

```bash
curl -s http://localhost:8080/health -H "X-API-Key: change-me-please" | jq
```

Disable (dev only):

```bash
AUTH_ENABLED=false
```

---

## Rate limiting

Enabled by default:

- `RATE_LIMIT_ENABLED=true`
- `RATE_LIMIT_DEFAULT=60 per minute`

The service applies the limit per client IP.

---

## Ingest API

### `POST /ingest`

Accepts:
- Raw body: `application/json`, `application/xml`, `text/csv`
- File upload: `multipart/form-data` with field `file`

Returns an event envelope, saves the raw payload to:
- `/data/inbox` always
- `/data/archive` if parsed OK (and validation OK)
- `/data/failed` if parsing or validation fails

### Examples (quick demos)

You can use the included payloads in `examples/`.

#### JSON

```bash
curl -s -X POST http://localhost:8080/ingest   -H "X-API-Key: change-me-please"   -H "Content-Type: application/json"   --data-binary @examples/sample.json | jq
```

#### CSV

```bash
curl -s -X POST http://localhost:8080/ingest   -H "X-API-Key: change-me-please"   -H "Content-Type: text/csv"   --data-binary @examples/sample.csv | jq
```

#### XML

```bash
curl -s -X POST http://localhost:8080/ingest   -H "X-API-Key: change-me-please"   -H "Content-Type: application/xml"   --data-binary @examples/sample.xml | jq
```

#### Upload file

```bash
curl -s -X POST http://localhost:8080/ingest   -H "X-API-Key: change-me-please"   -F "file=@examples/sample.csv" | jq
```

---

## Validation (Pydantic + rules)

Validation is enabled by default:

- `VALIDATION_ENABLED=true`
- `REQUIRED_FIELDS=id`
- `MAX_RECORDS=5000`

Rules:
- If payload is a dict/object: required keys must exist.
- If payload is a list of dicts (CSV rows, JSON arrays): each row must include required keys and total rows must be <= MAX_RECORDS.

Failures return HTTP `422` and the payload is copied to `/data/failed`.

---

## Forwarding

Forwarding is controlled by:

- `FORWARD_ENABLED=true|false`
- `FORWARD_ASYNC=true|false`
- `FORWARD_URLS=rest:<url>,esbulk:<url>,s3:s3://bucket/prefix`
- `FORWARD_TIMEOUT_SECONDS=10`
- `FORWARD_INCLUDE_RAW=true|false`

### Async forwarding (recommended)

When `FORWARD_ASYNC=true`, `/ingest` enqueues a Celery task and returns immediately with:
- `forward_queued: true`
- `forward_task_id: ...`

The `worker` service executes the forwarding in the background.

### Check task status

`GET /tasks/<task_id>`

```bash
curl -s http://localhost:8080/tasks/<task_id> -H "X-API-Key: change-me-please" | jq
```

---

## Destination connectors

### REST connector

`rest:https://example.com/endpoint`

Sends the event envelope to the destination via `POST` (JSON).

### Elasticsearch bulk connector (NDJSON)

`esbulk:http://localhost:9200/_bulk`

Builds an NDJSON bulk request using `ES_INDEX` (default `ingest`).
Each document is the normalized parsed payload `data` (one doc per row/record).

### S3 connector

`s3:s3://my-bucket/prefix`

Uploads the event envelope JSON as `prefix/<event_id>.json`.
Requires AWS credentials available to the container (env/role).

---

## Running tests

Pytest API smoke tests are included in `tests/`.

```bash
pip install -r requirements.txt
pytest -q
```

Or using the Makefile:

```bash
make test
```

---

## Makefile helpers

- `make up` - builds and runs docker compose
- `make down` - stops containers
- `make logs` - tails compose logs
- `make test` - runs pytest locally

---

Happy shipping. 📦🐍
