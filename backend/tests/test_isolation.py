"""Per-user isolation: user B must not see or touch user A's case data.

Non-owner access returns 404 (not 403) so case existence isn't leaked.
"""
import pytest


def _headers(client, username):
    client.post("/api/v1/auth/register", json={
        "username": username, "email": f"{username}@example.com", "password": "pass1234",
    })
    token = client.post("/api/v1/auth/login", json={
        "username": username, "password": "pass1234",
    }).json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def setup_case(client):
    a = _headers(client, "analyst_a")
    b = _headers(client, "analyst_b")
    case_id = client.post("/api/v1/cases", json={"title": "Op Fictional"}, headers=a).json()["data"]["id"]
    entity_id = client.post("/api/v1/entities", json={
        "case_id": case_id, "name": "Fictional Org", "type": "organisation",
    }, headers=a).json()["data"]["id"]
    return a, b, case_id, entity_id


def test_case_list_isolated(client, setup_case):
    a, b, case_id, _ = setup_case
    assert [c["id"] for c in client.get("/api/v1/cases", headers=b).json()["data"]] == []
    assert case_id in [c["id"] for c in client.get("/api/v1/cases", headers=a).json()["data"]]


def test_case_get_patch_delete_isolated(client, setup_case):
    _, b, case_id, _ = setup_case
    assert client.get(f"/api/v1/cases/{case_id}", headers=b).status_code == 404
    assert client.patch(f"/api/v1/cases/{case_id}", json={"title": "Hijack"}, headers=b).status_code == 404
    assert client.delete(f"/api/v1/cases/{case_id}", headers=b).status_code == 404


def test_entities_isolated(client, setup_case):
    _, b, case_id, entity_id = setup_case
    assert client.get(f"/api/v1/entities?case_id={case_id}", headers=b).status_code == 404
    assert client.get(f"/api/v1/entities/{entity_id}", headers=b).status_code == 404
    assert client.patch(f"/api/v1/entities/{entity_id}", json={"name": "Hijack"}, headers=b).status_code == 404
    assert client.delete(f"/api/v1/entities/{entity_id}", headers=b).status_code == 404
    assert client.post("/api/v1/entities", json={
        "case_id": case_id, "name": "Plant", "type": "person",
    }, headers=b).status_code == 404


def test_relationships_intel_alerts_isolated(client, setup_case):
    a, b, case_id, _entity_id = setup_case
    assert client.get(f"/api/v1/relationships?case_id={case_id}", headers=b).status_code == 404
    assert client.get(f"/api/v1/intel?case_id={case_id}", headers=b).status_code == 404
    assert client.post("/api/v1/intel", json={
        "case_id": case_id, "title": "Plant", "content": "x",
    }, headers=b).status_code == 404
    assert client.get(f"/api/v1/alerts?case_id={case_id}", headers=b).status_code == 404
    assert client.post("/api/v1/alerts", json={
        "case_id": case_id, "message": "Plant",
    }, headers=b).status_code == 404
    alert_id = client.post("/api/v1/alerts", json={
        "case_id": case_id, "message": "Real alert",
    }, headers=a).json()["data"]["id"]
    assert client.patch(f"/api/v1/alerts/{alert_id}/acknowledge", headers=b).status_code == 404
    assert client.delete(f"/api/v1/alerts/{alert_id}", headers=b).status_code == 404


def test_osint_analytics_notes_isolated(client, setup_case):
    _, b, case_id, entity_id = setup_case
    assert client.get(f"/api/v1/osint/results?case_id={case_id}", headers=b).status_code == 404
    assert client.post("/api/v1/osint/search", json={
        "entity_id": entity_id, "entity_name": "Fictional Org",
    }, headers=b).status_code == 404
    assert client.get(f"/api/v1/analytics/results?case_id={case_id}", headers=b).status_code == 404
    assert client.post(f"/api/v1/analytics/run?case_id={case_id}", headers=b).status_code == 404
    assert client.get(f"/api/v1/notes?case_id={case_id}", headers=b).status_code == 404
    assert client.post("/api/v1/notes", json={
        "case_id": case_id, "body": "plant",
    }, headers=b).status_code == 404


def test_stats_and_global_analytics_isolated(client, setup_case):
    _, b, _, _ = setup_case
    stats = client.get("/api/v1/stats", headers=b).json()["data"]
    assert stats["total_cases"] == 0 and stats["total_entities"] == 0
    glob = client.get("/api/v1/analytics/global", headers=b).json()["data"]
    assert glob["top_entities"] == []


def test_assignee_cannot_reshare_and_cross_case_blocked(client, setup_case):
    a, b, case_id, entity_id = setup_case
    b_id = client.get("/api/v1/auth/me", headers=b).json()["data"]["id"]
    # Creator assigns to B; B can now see the case but cannot re-share it.
    assert client.patch(f"/api/v1/cases/{case_id}", json={"assigned_to": b_id}, headers=a).status_code == 200
    assert client.get(f"/api/v1/cases/{case_id}", headers=b).status_code == 200
    c = _headers(client, "analyst_c")
    c_id = client.get("/api/v1/auth/me", headers=c).json()["data"]["id"]
    assert client.patch(f"/api/v1/cases/{case_id}", json={"assigned_to": c_id}, headers=b).status_code == 403
    # Cross-case relationship blocked.
    case2 = client.post("/api/v1/cases", json={"title": "Other"}, headers=a).json()["data"]["id"]
    e2 = client.post("/api/v1/entities", json={
        "case_id": case2, "name": "Other Org", "type": "organisation",
    }, headers=a).json()["data"]["id"]
    assert client.post("/api/v1/relationships", json={
        "entity_a": entity_id, "entity_b": e2, "relationship_type": "knows",
    }, headers=a).status_code == 422
    # Alert cannot reference an entity from another case.
    assert client.post("/api/v1/alerts", json={
        "case_id": case_id, "entity_id": e2, "message": "plant",
    }, headers=a).status_code == 422
