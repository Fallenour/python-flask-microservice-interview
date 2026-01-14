import os
import pytest

from app.main import create_app

@pytest.fixture()
def client():
    os.environ["AUTH_ENABLED"] = "true"
    os.environ["API_KEY"] = "testkey"
    os.environ["RATE_LIMIT_ENABLED"] = "false"
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()

def test_health_requires_key(client):
    r = client.get("/health")
    assert r.status_code == 401

def test_health_ok(client):
    r = client.get("/health", headers={"X-API-Key":"testkey"})
    assert r.status_code == 200
    data = r.get_json()
    assert data["ok"] is True
