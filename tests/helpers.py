"""Shared helpers for API tests."""

from __future__ import annotations

import uuid

from fastapi.testclient import TestClient


def unique_email(prefix: str = "user") -> str:
    return f"{prefix}_{uuid.uuid4().hex[:10]}@test.example.com"


def login_json(client: TestClient, email: str, password: str):
    return client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def token_for(client: TestClient, email: str, password: str) -> str:
    r = login_json(client, email, password)
    assert r.status_code == 200, r.text
    return r.json()["access_token"]
