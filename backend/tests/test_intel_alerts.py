import pytest


@pytest.fixture
def auth_headers(client):
    client.post("/api/v1/auth/register", json={
        "username": "intelanalyst", "email": "intel@cipher.gov", "password": "pass1234"
    })
    token = client.post("/api/v1/auth/login", json={
        "username": "intelanalyst", "password": "pass1234"
    }).json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def case_id(client, auth_headers):
    return client.post("/api/v1/cases", json={"title": "Op Intel Test"}, headers=auth_headers).json()["data"]["id"]


@pytest.fixture
def entity_id(client, auth_headers, case_id):
    return client.post("/api/v1/entities", json={
        "case_id": case_id, "name": "Target Alpha", "type": "person"
    }, headers=auth_headers).json()["data"]["id"]


# ── Intel Reports ─────────────────────────────────────────────────────────────

def test_create_intel_report(client, auth_headers, case_id):
    resp = client.post("/api/v1/intel", json={
        "case_id": case_id,
        "content": "Subject observed at Waterloo Station at 14:00.",
        "title": "Sighting Report",
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["content"] == "Subject observed at Waterloo Station at 14:00."
    assert data["title"] == "Sighting Report"
    assert data["source"] == "manual"
    assert data["confidence"] == 0.5
    assert data["case_id"] == case_id


def test_create_intel_with_source_and_confidence(client, auth_headers, case_id):
    resp = client.post("/api/v1/intel", json={
        "case_id": case_id,
        "content": "OSINT data retrieved from public records.",
        "source": "osint",
        "confidence": 0.8,
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["source"] == "osint"
    assert data["confidence"] == 0.8


def test_invalid_intel_source_rejected(client, auth_headers, case_id):
    resp = client.post("/api/v1/intel", json={
        "case_id": case_id, "content": "Bad source.", "source": "rumour"
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_intel_confidence_out_of_range_rejected(client, auth_headers, case_id):
    resp = client.post("/api/v1/intel", json={
        "case_id": case_id, "content": "Test.", "confidence": 1.5
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_create_intel_nonexistent_case(client, auth_headers):
    resp = client.post("/api/v1/intel", json={
        "case_id": "00000000-0000-0000-0000-000000000000", "content": "Ghost report."
    }, headers=auth_headers)
    assert resp.status_code == 404


def test_list_intel_for_case(client, auth_headers, case_id):
    client.post("/api/v1/intel", json={"case_id": case_id, "content": "Report A"}, headers=auth_headers)
    client.post("/api/v1/intel", json={"case_id": case_id, "content": "Report B"}, headers=auth_headers)
    resp = client.get(f"/api/v1/intel?case_id={case_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) >= 2


def test_list_intel_filter_by_source(client, auth_headers, case_id):
    client.post("/api/v1/intel", json={"case_id": case_id, "content": "News item", "source": "news"}, headers=auth_headers)
    resp = client.get(f"/api/v1/intel?case_id={case_id}&source=news", headers=auth_headers)
    assert resp.status_code == 200
    for report in resp.json()["data"]:
        assert report["source"] == "news"


def test_list_intel_requires_case_id(client, auth_headers):
    resp = client.get("/api/v1/intel", headers=auth_headers)
    assert resp.status_code == 422


def test_get_intel_report(client, auth_headers, case_id):
    report_id = client.post("/api/v1/intel", json={
        "case_id": case_id, "content": "Specific report."
    }, headers=auth_headers).json()["data"]["id"]
    resp = client.get(f"/api/v1/intel/{report_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["id"] == report_id


def test_get_intel_report_not_found(client, auth_headers):
    resp = client.get("/api/v1/intel/00000000-0000-0000-0000-000000000000", headers=auth_headers)
    assert resp.status_code == 404


def test_delete_intel_report(client, auth_headers, case_id):
    report_id = client.post("/api/v1/intel", json={
        "case_id": case_id, "content": "To delete."
    }, headers=auth_headers).json()["data"]["id"]
    assert client.delete(f"/api/v1/intel/{report_id}", headers=auth_headers).status_code == 200
    assert client.get(f"/api/v1/intel/{report_id}", headers=auth_headers).status_code == 404


# ── Alerts ────────────────────────────────────────────────────────────────────

def test_create_alert(client, auth_headers, case_id):
    resp = client.post("/api/v1/alerts", json={
        "case_id": case_id,
        "message": "Unusual activity detected on case.",
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["message"] == "Unusual activity detected on case."
    assert data["severity"] == "low"
    assert data["is_read"] is False
    assert data["case_id"] == case_id


def test_create_alert_with_severity_and_entity(client, auth_headers, case_id, entity_id):
    resp = client.post("/api/v1/alerts", json={
        "case_id": case_id,
        "entity_id": entity_id,
        "message": "High-risk entity flagged.",
        "severity": "high",
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["severity"] == "high"
    assert data["entity_id"] == entity_id


def test_invalid_alert_severity_rejected(client, auth_headers, case_id):
    resp = client.post("/api/v1/alerts", json={
        "case_id": case_id, "message": "Bad severity.", "severity": "extreme"
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_create_alert_nonexistent_case(client, auth_headers):
    resp = client.post("/api/v1/alerts", json={
        "case_id": "00000000-0000-0000-0000-000000000000", "message": "Ghost alert."
    }, headers=auth_headers)
    assert resp.status_code == 404


def test_list_alerts_for_case(client, auth_headers, case_id):
    client.post("/api/v1/alerts", json={"case_id": case_id, "message": "Alert 1"}, headers=auth_headers)
    client.post("/api/v1/alerts", json={"case_id": case_id, "message": "Alert 2"}, headers=auth_headers)
    resp = client.get(f"/api/v1/alerts?case_id={case_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) >= 2


def test_list_alerts_filter_unread(client, auth_headers, case_id):
    client.post("/api/v1/alerts", json={"case_id": case_id, "message": "Unread alert"}, headers=auth_headers)
    resp = client.get(f"/api/v1/alerts?case_id={case_id}&unread_only=true", headers=auth_headers)
    assert resp.status_code == 200
    for alert in resp.json()["data"]:
        assert alert["is_read"] is False


def test_list_alerts_requires_case_id(client, auth_headers):
    resp = client.get("/api/v1/alerts", headers=auth_headers)
    assert resp.status_code == 422


def test_acknowledge_alert(client, auth_headers, case_id):
    alert_id = client.post("/api/v1/alerts", json={
        "case_id": case_id, "message": "To acknowledge."
    }, headers=auth_headers).json()["data"]["id"]
    resp = client.patch(f"/api/v1/alerts/{alert_id}/acknowledge", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["is_read"] is True


def test_acknowledge_nonexistent_alert(client, auth_headers):
    resp = client.patch("/api/v1/alerts/00000000-0000-0000-0000-000000000000/acknowledge", headers=auth_headers)
    assert resp.status_code == 404


def test_delete_alert(client, auth_headers, case_id):
    alert_id = client.post("/api/v1/alerts", json={
        "case_id": case_id, "message": "To delete."
    }, headers=auth_headers).json()["data"]["id"]
    assert client.delete(f"/api/v1/alerts/{alert_id}", headers=auth_headers).status_code == 200
