"""Dashboard aggregation endpoints."""

from decimal import Decimal

from fastapi.testclient import TestClient


def test_summary_shape_and_totals(client: TestClient, admin_headers: dict[str, str]):
    r = client.get("/api/v1/dashboard/summary", headers=admin_headers)
    assert r.status_code == 200
    data = r.json()
    assert "total_income" in data and "total_expense" in data and "net_balance" in data
    assert "record_count" in data and "category_totals" in data
    income = Decimal(data["total_income"])
    expense = Decimal(data["total_expense"])
    net = Decimal(data["net_balance"])
    assert net == income - expense


def test_recent_returns_list(client: TestClient, viewer_headers: dict[str, str]):
    r = client.get("/api/v1/dashboard/recent", headers=viewer_headers, params={"limit": 5})
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_trends_monthly_and_weekly(client: TestClient, analyst_headers: dict[str, str]):
    m = client.get("/api/v1/dashboard/trends", headers=analyst_headers, params={"granularity": "monthly"})
    assert m.status_code == 200
    assert m.json()["granularity"] == "monthly"
    assert "points" in m.json()

    w = client.get("/api/v1/dashboard/trends", headers=analyst_headers, params={"granularity": "weekly"})
    assert w.status_code == 200
    assert w.json()["granularity"] == "weekly"


def test_viewer_can_dashboard_but_not_records(client: TestClient, viewer_headers: dict[str, str]):
    assert client.get("/api/v1/dashboard/summary", headers=viewer_headers).status_code == 200
    assert client.get("/api/v1/records", headers=viewer_headers).status_code == 403
