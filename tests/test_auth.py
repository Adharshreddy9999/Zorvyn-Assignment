"""Login, register, inactive account."""

from fastapi.testclient import TestClient

from tests.helpers import login_json, unique_email


def test_login_success_admin(client: TestClient):
    r = login_json(client, "admin@example.com", "Adminpass123")
    assert r.status_code == 200
    data = r.json()
    assert "access_token" in data
    assert data.get("token_type") == "bearer"


def test_login_wrong_password_401(client: TestClient):
    r = login_json(client, "admin@example.com", "wrong-password")
    assert r.status_code == 401
    assert r.json()["detail"] == "Incorrect email or password"


def test_login_unknown_user_401(client: TestClient):
    r = login_json(client, "nope@example.com", "x")
    assert r.status_code == 401


def test_register_creates_viewer(client: TestClient):
    email = unique_email("reg")
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "Validpass1", "full_name": "Reg User"},
    )
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == email
    assert body["role"] == "viewer"
    assert body["is_active"] is True


def test_register_duplicate_email_409(client: TestClient):
    email = unique_email("dup")
    payload = {"email": email, "password": "Validpass1", "full_name": "A"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    r2 = client.post("/api/v1/auth/register", json=payload)
    assert r2.status_code == 409


def test_login_inactive_403(client: TestClient, admin_headers: dict[str, str]):
    email = unique_email("inact")
    created = client.post(
        "/api/v1/users",
        headers=admin_headers,
        json={
            "email": email,
            "password": "Validpass1",
            "full_name": "Inactive",
            "role": "viewer",
        },
    )
    assert created.status_code == 201
    uid = created.json()["id"]
    patch = client.patch(
        f"/api/v1/users/{uid}",
        headers=admin_headers,
        json={"is_active": False},
    )
    assert patch.status_code == 200
    r = login_json(client, email, "Validpass1")
    assert r.status_code == 403
    assert "inactive" in r.json()["detail"].lower()
