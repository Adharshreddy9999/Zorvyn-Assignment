import pytest
from fastapi.testclient import TestClient

from app.core.permissions import ROLE_PERMISSIONS, Permission
from app.models.user import UserRole


def test_viewer_cannot_read_records(client: TestClient):
    r = client.post(
        "/api/v1/auth/login",
        json={"email": "viewer@example.com", "password": "Viewerpass123"},
    )
    assert r.status_code == 200
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/v1/dashboard/summary", headers=h).status_code == 200
    denied = client.get("/api/v1/records", headers=h)
    assert denied.status_code == 403
    assert "read_records" in denied.json()["detail"]["required"]


def test_analyst_can_read_not_write(client: TestClient):
    r = client.post(
        "/api/v1/auth/login",
        json={"email": "analyst@example.com", "password": "Analystpass123"},
    )
    assert r.status_code == 200
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/v1/records", headers=h).status_code == 200
    create = client.post(
        "/api/v1/records",
        headers=h,
        json={
            "amount": "10.00",
            "entry_type": "expense",
            "category": "Test",
            "entry_date": "2024-01-15",
            "notes": None,
        },
    )
    assert create.status_code == 403


def test_admin_full_access(client: TestClient):
    r = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "Adminpass123"},
    )
    assert r.status_code == 200
    token = r.json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/v1/users", headers=h).status_code == 200
    assert client.get("/api/v1/records", headers=h).status_code == 200


def test_role_matrix_covers_assignment():
    assert ROLE_PERMISSIONS[UserRole.viewer] == frozenset({Permission.read_dashboard})
    assert Permission.read_records in ROLE_PERMISSIONS[UserRole.analyst]
    assert Permission.write_records in ROLE_PERMISSIONS[UserRole.admin]


def test_validation_error_shape(client: TestClient):
    r = client.post("/api/v1/auth/register", json={"email": "bad", "password": "short"})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
