import pytest

from app.services.crypto import decrypt, encrypt


def test_encrypt_decrypt_roundtrip():
    plaintext = "Top secret field observation."
    enc, iv = encrypt(plaintext, "test_key_for_unit_testing_only_32b")
    assert enc != plaintext
    assert iv != ""
    result = decrypt(enc, iv, "test_key_for_unit_testing_only_32b")
    assert result == plaintext


def test_different_plaintexts_produce_different_ciphertexts():
    key = "test_key_for_unit_testing_only_32b"
    enc1, _ = encrypt("message one", key)
    enc2, _ = encrypt("message two", key)
    assert enc1 != enc2


def test_same_plaintext_different_ivs():
    key = "test_key_for_unit_testing_only_32b"
    enc1, iv1 = encrypt("same message", key)
    enc2, iv2 = encrypt("same message", key)
    assert iv1 != iv2
    assert enc1 != enc2


@pytest.fixture
def auth_headers(client):
    client.post("/api/v1/auth/register", json={
        "username": "noteanalyst", "email": "notes@cipher.gov", "password": "pass1234"
    })
    token = client.post("/api/v1/auth/login", json={
        "username": "noteanalyst", "password": "pass1234"
    }).json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def case_id(client, auth_headers):
    return client.post(
        "/api/v1/cases", json={"title": "Op Notes Test"}, headers=auth_headers
    ).json()["data"]["id"]


def test_create_note(client, auth_headers, case_id):
    resp = client.post(
        "/api/v1/notes",
        json={"case_id": case_id, "body": "Subject left the building at 14:32."},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "id" in data
    assert data["case_id"] == case_id
    assert data["body"] is None  # body not returned on write — encrypted and discarded


def test_create_note_invalid_case(client, auth_headers):
    resp = client.post(
        "/api/v1/notes",
        json={"case_id": "00000000-0000-0000-0000-000000000000", "body": "Test"},
        headers=auth_headers,
    )
    assert resp.status_code == 404


def test_create_note_requires_auth(client, auth_headers):
    case_id = client.post(
        "/api/v1/cases", json={"title": "Auth Test Case"}, headers=auth_headers
    ).json()["data"]["id"]
    resp = client.post(
        "/api/v1/notes",
        json={"case_id": case_id, "body": "No auth"},
    )
    assert resp.status_code == 401  # unauthenticated (was 403 pre-refresh)


def test_list_notes_returns_decrypted_body(client, auth_headers, case_id):
    body_text = "Subject met with unknown contact at Victoria Station."
    client.post(
        "/api/v1/notes",
        json={"case_id": case_id, "body": body_text},
        headers=auth_headers,
    )
    resp = client.get(f"/api/v1/notes?case_id={case_id}", headers=auth_headers)
    assert resp.status_code == 200
    notes = resp.json()["data"]
    assert len(notes) == 1
    assert notes[0]["body"] == body_text


def test_list_notes(client, auth_headers, case_id):
    client.post(
        "/api/v1/notes",
        json={"case_id": case_id, "body": "First note"},
        headers=auth_headers,
    )
    client.post(
        "/api/v1/notes",
        json={"case_id": case_id, "body": "Second note"},
        headers=auth_headers,
    )
    resp = client.get(f"/api/v1/notes?case_id={case_id}", headers=auth_headers)
    assert resp.status_code == 200
    notes = resp.json()["data"]
    assert len(notes) == 2
    assert all(n["body"] is not None for n in notes)  # bodies returned decrypted


def test_list_notes_owner_isolation(client, auth_headers, case_id):
    # User A writes a note in user A's case
    client.post(
        "/api/v1/notes",
        json={"case_id": case_id, "body": "Eyes only — analyst A."},
        headers=auth_headers,
    )
    # User B registers and logs in
    client.post("/api/v1/auth/register", json={
        "username": "analyst_b", "email": "b@cipher.gov", "password": "pass1234"
    })
    token_b = client.post("/api/v1/auth/login", json={
        "username": "analyst_b", "password": "pass1234"
    }).json()["data"]["access_token"]
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # User B cannot see user A's case at all (per-user isolation)
    resp = client.get(f"/api/v1/notes?case_id={case_id}", headers=headers_b)
    assert resp.status_code == 404

    # User B cannot write a note into user A's case either
    resp = client.post(
        "/api/v1/notes",
        json={"case_id": case_id, "body": "Eyes only — analyst B."},
        headers=headers_b,
    )
    assert resp.status_code == 404

    # User A cannot see user B's note
    resp = client.get(f"/api/v1/notes?case_id={case_id}", headers=auth_headers)
    assert resp.status_code == 200
    notes = resp.json()["data"]
    # User A should only see their own note (1), not B's
    assert len(notes) == 1
    assert notes[0]["body"] == "Eyes only — analyst A."
