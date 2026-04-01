"""User management (admin-only)."""

from fastapi.testclient import TestClient

from tests.helpers import unique_email


def test_list_users_admin_200(client: TestClient, admin_headers: dict[str, str]):
    r = client.get("/api/v1/users", headers=admin_headers)
    assert r.status_code == 200
    emails = {u["email"] for u in r.json()}
    assert "admin@example.com" in emails


def test_users_forbidden_for_analyst(client: TestClient, analyst_headers: dict[str, str]):
    assert client.get("/api/v1/users", headers=analyst_headers).status_code == 403


def test_users_forbidden_for_viewer(client: TestClient, viewer_headers: dict[str, str]):
    assert client.get("/api/v1/users", headers=viewer_headers).status_code == 403


def test_create_get_patch_user(client: TestClient, admin_headers: dict[str, str]):
    email = unique_email("staff")
    create = client.post(
        "/api/v1/users",
        headers=admin_headers,
        json={
            "email": email,
            "password": "Validpass1",
            "full_name": "Staff",
            "role": "analyst",
        },
    )
    assert create.status_code == 201
    uid = create.json()["id"]
    one = client.get(f"/api/v1/users/{uid}", headers=admin_headers)
    assert one.status_code == 200
    assert one.json()["email"] == email
    patched = client.patch(
        f"/api/v1/users/{uid}",
        headers=admin_headers,
        json={"full_name": "Staff Updated", "role": "viewer"},
    )
    assert patched.status_code == 200
    assert patched.json()["full_name"] == "Staff Updated"
    assert patched.json()["role"] == "viewer"


def test_create_user_duplicate_email_409(client: TestClient, admin_headers: dict[str, str]):
    email = unique_email("dupu")
    body = {
        "email": email,
        "password": "Validpass1",
        "full_name": "X",
        "role": "viewer",
    }
    assert client.post("/api/v1/users", headers=admin_headers, json=body).status_code == 201
    r2 = client.post("/api/v1/users", headers=admin_headers, json=body)
    assert r2.status_code == 409


def test_get_user_404(client: TestClient, admin_headers: dict[str, str]):
    r = client.get("/api/v1/users/999999", headers=admin_headers)
    assert r.status_code == 404


def test_admin_cannot_deactivate_self(client: TestClient, admin_headers: dict[str, str]):
    lst = client.get("/api/v1/users", headers=admin_headers)
    admin_id = next(u["id"] for u in lst.json() if u["email"] == "admin@example.com")
    r = client.patch(
        f"/api/v1/users/{admin_id}",
        headers=admin_headers,
        json={"is_active": False},
    )
    assert r.status_code == 400
    assert "deactivate" in r.json()["detail"].lower()
