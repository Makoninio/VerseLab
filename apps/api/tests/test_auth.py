from fastapi.testclient import TestClient


def test_signup(client: TestClient):
    resp = client.post("/auth/signup", json={"email": "user@test.com", "password": "pass123"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_signup_duplicate_email(client: TestClient):
    client.post("/auth/signup", json={"email": "dup@test.com", "password": "pass"})
    resp = client.post("/auth/signup", json={"email": "dup@test.com", "password": "pass"})
    assert resp.status_code == 409


def test_login(client: TestClient):
    client.post("/auth/signup", json={"email": "login@test.com", "password": "pass123"})
    resp = client.post("/auth/login", json={"email": "login@test.com", "password": "pass123"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_wrong_password(client: TestClient):
    client.post("/auth/signup", json={"email": "wp@test.com", "password": "correct"})
    resp = client.post("/auth/login", json={"email": "wp@test.com", "password": "wrong"})
    assert resp.status_code == 401


def test_me(client: TestClient, auth_headers: dict):
    resp = client.get("/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "test@example.com"
