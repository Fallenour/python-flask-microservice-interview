import os
import pytest

from app.main import create_app

@pytest.fixture()
def client():
    os.environ["AUTH_ENABLED"] = "true"
    os.environ["API_KEY"] = "testkey"
    os.environ["RATE_LIMIT_ENABLED"] = "false"
    os.environ["FORWARD_ENABLED"] = "false"
    os.environ["VALIDATION_ENABLED"] = "true"
    os.environ["REQUIRED_FIELDS"] = "id"
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()

def test_ingest_json_validation_fail(client):
    r = client.post("/ingest", headers={"X-API-Key":"testkey","Content-Type":"application/json"}, data='{"x":1}')
    assert r.status_code == 422
    j = r.get_json()
    assert j["parse_ok"] is False

def test_ingest_json_ok(client):
    r = client.post("/ingest", headers={"X-API-Key":"testkey","Content-Type":"application/json"}, data='{"id":"1","x":1}')
    assert r.status_code == 200
    j = r.get_json()
    assert j["parse_ok"] is True
