def test_register_creates_user(client):
    resp = client.post("/api/v1/auth/register", json={
        "username": "analyst1",
        "email": "analyst1@cipher.gov",
        "password": "SecurePass123"
    })
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["username"] == "analyst1"
    assert "password_hash" not in data
    assert "password" not in data

def test_register_duplicate_username_fails(client):
    client.post("/api/v1/auth/register", json={
        "username": "dupuser", "email": "dup1@cipher.gov", "password": "pass1234"
    })
    resp = client.post("/api/v1/auth/register", json={
        "username": "dupuser", "email": "dup2@cipher.gov", "password": "pass1234"
    })
    assert resp.status_code == 400

def test_register_duplicate_email_fails(client):
    client.post("/api/v1/auth/register", json={
        "username": "user_a", "email": "shared@cipher.gov", "password": "pass1234"
    })
    resp = client.post("/api/v1/auth/register", json={
        "username": "user_b", "email": "shared@cipher.gov", "password": "pass1234"
    })
    assert resp.status_code == 400

def test_login_returns_token(client):
    client.post("/api/v1/auth/register", json={
        "username": "loginuser", "email": "login@cipher.gov", "password": "MyPassword"
    })
    resp = client.post("/api/v1/auth/login", json={
        "username": "loginuser", "password": "MyPassword"
    })
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_wrong_password_fails(client):
    client.post("/api/v1/auth/register", json={
        "username": "wrongpass", "email": "wrongpass@cipher.gov", "password": "correct"
    })
    resp = client.post("/api/v1/auth/login", json={
        "username": "wrongpass", "password": "wrong"
    })
    assert resp.status_code == 401

def test_me_returns_current_user(client):
    client.post("/api/v1/auth/register", json={
        "username": "meuser", "email": "me@cipher.gov", "password": "pass1234"
    })
    token = client.post("/api/v1/auth/login", json={
        "username": "meuser", "password": "pass1234"
    }).json()["data"]["access_token"]
    resp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["data"]["username"] == "meuser"
    assert resp.json()["data"]["clearance_level"] == 1

def test_me_without_token_returns_403(client):
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401  # unauthenticated (was 403 pre-refresh)
