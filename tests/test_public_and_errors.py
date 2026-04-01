"""Public routes, unauthenticated access, bad tokens."""

from fastapi.testclient import TestClient


def test_health(client: TestClient):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_root(client: TestClient):
    r = client.get("/")
    assert r.status_code == 200
    assert "docs" in r.json()


def test_protected_without_token_401(client: TestClient):
    r = client.get("/api/v1/records")
    assert r.status_code == 401
    assert r.json()["detail"] == "Not authenticated"


def test_protected_invalid_token_401(client: TestClient):
    r = client.get(
        "/api/v1/dashboard/summary",
        headers={"Authorization": "Bearer not-a-real-jwt"},
    )
    assert r.status_code == 401
