"""Financial records CRUD, filters, soft delete."""

from decimal import Decimal

from fastapi.testclient import TestClient


def _sample_record_payload():
    return {
        "amount": "99.50",
        "entry_type": "expense",
        "category": "IntegrationTest",
        "entry_date": "2024-06-01",
        "notes": "pytest create",
    }


def test_list_records_seed_data(client: TestClient, admin_headers: dict[str, str]):
    r = client.get("/api/v1/records", headers=admin_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["total"] >= 4
    assert len(data["items"]) >= 1
    assert "skip" in data and "limit" in data


def test_list_filter_category_and_type(client: TestClient, admin_headers: dict[str, str]):
    r = client.get(
        "/api/v1/records",
        headers=admin_headers,
        params={"category": "Food", "entry_type": "expense"},
    )
    assert r.status_code == 200
    for item in r.json()["items"]:
        assert item["category"] == "Food"
        assert item["entry_type"] == "expense"


def test_list_search_q(client: TestClient, admin_headers: dict[str, str]):
    r = client.get("/api/v1/records", headers=admin_headers, params={"q": "Salary"})
    assert r.status_code == 200
    assert r.json()["total"] >= 1


def test_list_pagination(client: TestClient, admin_headers: dict[str, str]):
    r = client.get("/api/v1/records", headers=admin_headers, params={"skip": 0, "limit": 2})
    assert r.status_code == 200
    assert len(r.json()["items"]) <= 2


def test_create_get_patch_delete_flow(client: TestClient, admin_headers: dict[str, str]):
    create = client.post("/api/v1/records", headers=admin_headers, json=_sample_record_payload())
    assert create.status_code == 201
    rid = create.json()["id"]
    assert create.json()["category"] == "IntegrationTest"

    one = client.get(f"/api/v1/records/{rid}", headers=admin_headers)
    assert one.status_code == 200
    assert Decimal(one.json()["amount"]) == Decimal("99.50")

    patch = client.patch(
        f"/api/v1/records/{rid}",
        headers=admin_headers,
        json={"amount": "100.00", "notes": "updated"},
    )
    assert patch.status_code == 200
    assert patch.json()["notes"] == "updated"

    deleted = client.delete(f"/api/v1/records/{rid}", headers=admin_headers)
    assert deleted.status_code == 204

    assert client.get(f"/api/v1/records/{rid}", headers=admin_headers).status_code == 404


def test_soft_deleted_excluded_from_list(client: TestClient, admin_headers: dict[str, str]):
    create = client.post("/api/v1/records", headers=admin_headers, json=_sample_record_payload())
    rid = create.json()["id"]
    total_before = client.get("/api/v1/records", headers=admin_headers).json()["total"]
    client.delete(f"/api/v1/records/{rid}", headers=admin_headers)
    total_after = client.get("/api/v1/records", headers=admin_headers).json()["total"]
    assert total_after == total_before - 1


def test_get_record_404(client: TestClient, admin_headers: dict[str, str]):
    assert client.get("/api/v1/records/999999", headers=admin_headers).status_code == 404


def test_create_record_validation_422(client: TestClient, admin_headers: dict[str, str]):
    r = client.post(
        "/api/v1/records",
        headers=admin_headers,
        json={"amount": "-5", "entry_type": "expense", "category": "x", "entry_date": "2024-01-01"},
    )
    assert r.status_code == 422


def test_analyst_cannot_write(client: TestClient, analyst_headers: dict[str, str]):
    r = client.post(
        "/api/v1/records",
        headers=analyst_headers,
        json=_sample_record_payload(),
    )
    assert r.status_code == 403
