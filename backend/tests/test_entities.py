import pytest


@pytest.fixture
def auth_headers(client):
    client.post("/api/v1/auth/register", json={
        "username": "entityanalyst", "email": "entities@cipher.gov", "password": "pass1234"
    })
    token = client.post("/api/v1/auth/login", json={
        "username": "entityanalyst", "password": "pass1234"
    }).json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def case_id(client, auth_headers):
    resp = client.post("/api/v1/cases", json={"title": "Op Entity Test"}, headers=auth_headers)
    return resp.json()["data"]["id"]


# ── Entity CRUD ────────────────────────────────────────────────────────────────

def test_create_entity(client, auth_headers, case_id):
    resp = client.post("/api/v1/entities", json={
        "case_id": case_id, "name": "John Doe", "type": "person"
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["name"] == "John Doe"
    assert data["type"] == "person"
    assert data["risk_score"] == 0.0
    assert data["case_id"] == case_id


def test_create_entity_with_metadata(client, auth_headers, case_id):
    resp = client.post("/api/v1/entities", json={
        "case_id": case_id,
        "name": "GCHQ HQ",
        "type": "location",
        "metadata": {"country": "UK", "lat": 51.9},
    }, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["metadata"]["country"] == "UK"


def test_invalid_entity_type_rejected(client, auth_headers, case_id):
    resp = client.post("/api/v1/entities", json={
        "case_id": case_id, "name": "X", "type": "spaceship"
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_create_entity_nonexistent_case(client, auth_headers):
    resp = client.post("/api/v1/entities", json={
        "case_id": "00000000-0000-0000-0000-000000000000",
        "name": "Ghost", "type": "person"
    }, headers=auth_headers)
    assert resp.status_code == 404


def test_list_entities_for_case(client, auth_headers, case_id):
    client.post("/api/v1/entities", json={"case_id": case_id, "name": "Alpha", "type": "person"}, headers=auth_headers)
    client.post("/api/v1/entities", json={"case_id": case_id, "name": "Beta Corp", "type": "organisation"}, headers=auth_headers)
    resp = client.get(f"/api/v1/entities?case_id={case_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) >= 2


def test_list_entities_requires_case_id(client, auth_headers):
    resp = client.get("/api/v1/entities", headers=auth_headers)
    assert resp.status_code == 422


def test_get_entity(client, auth_headers, case_id):
    entity_id = client.post("/api/v1/entities", json={
        "case_id": case_id, "name": "Suspect A", "type": "person"
    }, headers=auth_headers).json()["data"]["id"]
    resp = client.get(f"/api/v1/entities/{entity_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["id"] == entity_id


def test_get_entity_not_found(client, auth_headers):
    resp = client.get("/api/v1/entities/00000000-0000-0000-0000-000000000000", headers=auth_headers)
    assert resp.status_code == 404


def test_update_entity(client, auth_headers, case_id):
    entity_id = client.post("/api/v1/entities", json={
        "case_id": case_id, "name": "Old Name", "type": "person"
    }, headers=auth_headers).json()["data"]["id"]
    resp = client.patch(f"/api/v1/entities/{entity_id}", json={
        "name": "New Name", "risk_score": 0.75
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["name"] == "New Name"
    assert data["risk_score"] == 0.75


def test_delete_entity(client, auth_headers, case_id):
    entity_id = client.post("/api/v1/entities", json={
        "case_id": case_id, "name": "To Remove", "type": "person"
    }, headers=auth_headers).json()["data"]["id"]
    assert client.delete(f"/api/v1/entities/{entity_id}", headers=auth_headers).status_code == 200
    assert client.get(f"/api/v1/entities/{entity_id}", headers=auth_headers).status_code == 404


def test_unauthenticated_entity_request_fails(client, case_id):
    resp = client.get(f"/api/v1/entities?case_id={case_id}")
    assert resp.status_code == 401  # unauthenticated (was 403 pre-refresh)


# ── Relationship CRUD ──────────────────────────────────────────────────────────

@pytest.fixture
def two_entities(client, auth_headers, case_id):
    a = client.post("/api/v1/entities", json={"case_id": case_id, "name": "Entity A", "type": "person"}, headers=auth_headers).json()["data"]["id"]
    b = client.post("/api/v1/entities", json={"case_id": case_id, "name": "Entity B", "type": "organisation"}, headers=auth_headers).json()["data"]["id"]
    return a, b


def test_create_relationship(client, auth_headers, two_entities):
    a, b = two_entities
    resp = client.post("/api/v1/relationships", json={
        "entity_a": a, "entity_b": b, "relationship_type": "works_for"
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["entity_a"] == a
    assert data["entity_b"] == b
    assert data["relationship_type"] == "works_for"
    assert data["strength"] == 1.0


def test_create_relationship_with_strength_and_notes(client, auth_headers, two_entities):
    a, b = two_entities
    resp = client.post("/api/v1/relationships", json={
        "entity_a": a, "entity_b": b,
        "relationship_type": "knows",
        "strength": 0.4,
        "notes": "Met at conference"
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["strength"] == 0.4
    assert data["notes"] == "Met at conference"


def test_invalid_relationship_type_rejected(client, auth_headers, two_entities):
    a, b = two_entities
    resp = client.post("/api/v1/relationships", json={
        "entity_a": a, "entity_b": b, "relationship_type": "enemies_forever"
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_create_relationship_nonexistent_entity(client, auth_headers, two_entities):
    a, _ = two_entities
    resp = client.post("/api/v1/relationships", json={
        "entity_a": a,
        "entity_b": "00000000-0000-0000-0000-000000000000",
        "relationship_type": "knows"
    }, headers=auth_headers)
    assert resp.status_code == 404


def test_list_relationships_for_case(client, auth_headers, case_id, two_entities):
    a, b = two_entities
    client.post("/api/v1/relationships", json={"entity_a": a, "entity_b": b, "relationship_type": "knows"}, headers=auth_headers)
    resp = client.get(f"/api/v1/relationships?case_id={case_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) >= 1


def test_list_relationships_requires_case_id(client, auth_headers):
    resp = client.get("/api/v1/relationships", headers=auth_headers)
    assert resp.status_code == 422


def test_delete_relationship(client, auth_headers, two_entities, case_id):
    a, b = two_entities
    rel_id = client.post("/api/v1/relationships", json={
        "entity_a": a, "entity_b": b, "relationship_type": "knows"
    }, headers=auth_headers).json()["data"]["id"]
    assert client.delete(f"/api/v1/relationships/{rel_id}", headers=auth_headers).status_code == 200
    resp = client.get(f"/api/v1/relationships?case_id={case_id}", headers=auth_headers)
    assert all(r["id"] != rel_id for r in resp.json()["data"])
