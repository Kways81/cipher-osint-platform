import pytest


@pytest.fixture
def auth_headers(client):
    client.post("/api/v1/auth/register", json={
        "username": "statsanalyst", "email": "stats@cipher.gov", "password": "pass1234"
    })
    token = client.post("/api/v1/auth/login", json={
        "username": "statsanalyst", "password": "pass1234"
    }).json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_stats_returns_expected_shape(client, auth_headers):
    resp = client.get("/api/v1/stats", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "open_cases" in data
    assert "closed_cases" in data
    assert "archived_cases" in data
    assert "total_cases" in data
    assert "total_entities" in data
    assert resp.json()["success"] is True


def test_stats_counts_cases_by_status(client, auth_headers):
    client.post("/api/v1/cases", json={"title": "Open A"}, headers=auth_headers)
    client.post("/api/v1/cases", json={"title": "Open B"}, headers=auth_headers)
    case_id = client.post("/api/v1/cases", json={"title": "To Close"}, headers=auth_headers).json()["data"]["id"]
    client.patch(f"/api/v1/cases/{case_id}", json={"status": "closed"}, headers=auth_headers)

    resp = client.get("/api/v1/stats", headers=auth_headers)
    data = resp.json()["data"]
    assert data["open_cases"] == 2
    assert data["closed_cases"] == 1
    assert data["archived_cases"] == 0
    assert data["total_cases"] == 3


def test_stats_counts_entities(client, auth_headers):
    case_id = client.post("/api/v1/cases", json={"title": "Entity Case"}, headers=auth_headers).json()["data"]["id"]
    client.post("/api/v1/entities", json={
        "case_id": case_id, "name": "Alice", "type": "person"
    }, headers=auth_headers)
    client.post("/api/v1/entities", json={
        "case_id": case_id, "name": "ACME Corp", "type": "organisation"
    }, headers=auth_headers)

    resp = client.get("/api/v1/stats", headers=auth_headers)
    assert resp.json()["data"]["total_entities"] == 2


def test_stats_requires_auth(client):
    assert client.get("/api/v1/stats").status_code == 401  # unauthenticated (was 403 pre-refresh)
