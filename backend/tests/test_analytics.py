from unittest.mock import patch

import pytest


@pytest.fixture
def auth_headers(client):
    client.post("/api/v1/auth/register", json={
        "username": "analytician", "email": "analytics@cipher.gov", "password": "pass1234"
    })
    token = client.post("/api/v1/auth/login", json={
        "username": "analytician", "password": "pass1234"
    }).json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def case_id(client, auth_headers):
    resp = client.post("/api/v1/cases", json={"title": "Op Analytics"}, headers=auth_headers)
    return resp.json()["data"]["id"]


@pytest.fixture
def entity_id(client, auth_headers, case_id):
    resp = client.post("/api/v1/entities", json={
        "case_id": case_id, "name": "Alice", "type": "person"
    }, headers=auth_headers)
    return resp.json()["data"]["id"]


def test_run_analytics_404_unknown_case(client, auth_headers):
    resp = client.post(
        "/api/v1/analytics/run?case_id=00000000-0000-0000-0000-000000000000",
        headers=auth_headers,
    )
    assert resp.status_code == 404


def test_run_analytics_422_no_entities(client, auth_headers, case_id):
    resp = client.post(f"/api/v1/analytics/run?case_id={case_id}", headers=auth_headers)
    assert resp.status_code == 422


def test_run_analytics_success(client, auth_headers, case_id, entity_id):
    risk = [{"entity_id": entity_id, "risk_score": 0.75}]
    centrality = [{"entity_id": entity_id, "degree": 0, "betweenness": 0.0, "community": 1}]
    network = {"centrality": centrality, "paths": []}
    anomaly = []

    with patch("app.routers.analytics.run_risk_scoring", return_value=risk), \
         patch("app.routers.analytics.run_network_analysis", return_value=network), \
         patch("app.routers.analytics.run_anomaly_detection", return_value=anomaly):
        resp = client.post(f"/api/v1/analytics/run?case_id={case_id}", headers=auth_headers)

    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["status"] == "complete"
    assert data["case_id"] == case_id


def test_get_results_no_run(client, auth_headers, case_id):
    resp = client.get(f"/api/v1/analytics/results?case_id={case_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["run"] is None


def test_get_results_after_run(client, auth_headers, case_id, entity_id):
    risk = [{"entity_id": entity_id, "risk_score": 0.75}]
    network = {"centrality": [{"entity_id": entity_id, "degree": 0, "betweenness": 0.0, "community": 1}], "paths": []}

    with patch("app.routers.analytics.run_risk_scoring", return_value=risk), \
         patch("app.routers.analytics.run_network_analysis", return_value=network), \
         patch("app.routers.analytics.run_anomaly_detection", return_value=[]):
        client.post(f"/api/v1/analytics/run?case_id={case_id}", headers=auth_headers)

    resp = client.get(f"/api/v1/analytics/results?case_id={case_id}", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["run"]["status"] == "complete"
    assert len(data["entities"]) == 1


def test_get_global_returns_stats(client, auth_headers):
    resp = client.get("/api/v1/analytics/global", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "average_risk_score" in data
    assert "total_anomalies" in data
    assert "top_entities" in data
