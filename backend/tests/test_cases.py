import pytest


@pytest.fixture
def auth_headers(client):
    client.post("/api/v1/auth/register", json={
        "username": "caseanalyst", "email": "cases@cipher.gov", "password": "pass1234"
    })
    token = client.post("/api/v1/auth/login", json={
        "username": "caseanalyst", "password": "pass1234"
    }).json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_create_case(client, auth_headers):
    resp = client.post("/api/v1/cases", json={"title": "Op Nighthawk"}, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["title"] == "Op Nighthawk"
    assert data["status"] == "open"
    assert data["priority"] == "low"

def test_create_case_with_priority(client, auth_headers):
    resp = client.post("/api/v1/cases", json={"title": "Op Storm", "priority": "critical"}, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["priority"] == "critical"

def test_invalid_priority_rejected(client, auth_headers):
    resp = client.post("/api/v1/cases", json={"title": "Bad", "priority": "extreme"}, headers=auth_headers)
    assert resp.status_code == 422

def test_list_cases(client, auth_headers):
    client.post("/api/v1/cases", json={"title": "Case A"}, headers=auth_headers)
    client.post("/api/v1/cases", json={"title": "Case B"}, headers=auth_headers)
    resp = client.get("/api/v1/cases", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) >= 2

def test_list_cases_filter_by_status(client, auth_headers):
    client.post("/api/v1/cases", json={"title": "Open Case"}, headers=auth_headers)
    closed_id = client.post("/api/v1/cases", json={"title": "Closed Case"}, headers=auth_headers).json()["data"]["id"]
    client.patch(f"/api/v1/cases/{closed_id}", json={"status": "closed"}, headers=auth_headers)
    resp = client.get("/api/v1/cases?status=open", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data) == 1
    assert data[0]["status"] == "open"
    assert data[0]["title"] == "Open Case"

def test_get_case(client, auth_headers):
    case_id = client.post("/api/v1/cases", json={"title": "Op Falcon"}, headers=auth_headers).json()["data"]["id"]
    resp = client.get(f"/api/v1/cases/{case_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["id"] == case_id

def test_get_case_not_found(client, auth_headers):
    resp = client.get("/api/v1/cases/00000000-0000-0000-0000-000000000000", headers=auth_headers)
    assert resp.status_code == 404

def test_update_case(client, auth_headers):
    case_id = client.post("/api/v1/cases", json={"title": "Old Title"}, headers=auth_headers).json()["data"]["id"]
    resp = client.patch(f"/api/v1/cases/{case_id}", json={"title": "New Title", "status": "closed"}, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["title"] == "New Title"
    assert data["status"] == "closed"

def test_delete_case_by_creator(client, auth_headers):
    case_id = client.post("/api/v1/cases", json={"title": "To Delete"}, headers=auth_headers).json()["data"]["id"]
    assert client.delete(f"/api/v1/cases/{case_id}", headers=auth_headers).status_code == 200
    assert client.get(f"/api/v1/cases/{case_id}", headers=auth_headers).status_code == 404

def test_delete_case_by_non_creator_fails(client):
    client.post("/api/v1/auth/register", json={"username": "owner", "email": "owner@c.gov", "password": "pass1234"})
    client.post("/api/v1/auth/register", json={"username": "intruder", "email": "intruder@c.gov", "password": "pass1234"})
    owner_token = client.post("/api/v1/auth/login", json={"username": "owner", "password": "pass1234"}).json()["data"]["access_token"]
    intruder_token = client.post("/api/v1/auth/login", json={"username": "intruder", "password": "pass1234"}).json()["data"]["access_token"]
    case_id = client.post("/api/v1/cases", json={"title": "Owned"}, headers={"Authorization": f"Bearer {owner_token}"}).json()["data"]["id"]
    resp = client.delete(f"/api/v1/cases/{case_id}", headers={"Authorization": f"Bearer {intruder_token}"})
    assert resp.status_code == 404  # isolation: non-owner cannot see the case exists

def test_unauthenticated_request_fails(client):
    assert client.get("/api/v1/cases").status_code == 401  # unauthenticated (was 403 pre-refresh)
