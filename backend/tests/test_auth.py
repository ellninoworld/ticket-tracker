from tests.conftest import PASSWORD

NEW_USER = {"name": "Maria Silva", "email": "maria@example.com", "password": "secret1234"}


def test_register_creates_a_requester(client):
    response = client.post("/auth/register", json=NEW_USER)
    assert response.status_code == 201
    body = response.json()
    assert body["role"] == "requester"
    assert "password" not in body
    assert "password_hash" not in body


def test_register_rejects_duplicate_email(client):
    client.post("/auth/register", json=NEW_USER)
    assert client.post("/auth/register", json=NEW_USER).status_code == 409


def test_register_rejects_short_password(client):
    response = client.post("/auth/register", json={**NEW_USER, "password": "short"})
    assert response.status_code == 422


def test_login_returns_a_working_token(client):
    response = client.post("/auth/login", json={"email": "r1@example.com", "password": PASSWORD})
    assert response.status_code == 200
    token = response.json()["access_token"]

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "r1@example.com"


def test_login_rejects_wrong_password(client):
    response = client.post("/auth/login", json={"email": "r1@example.com", "password": "wrong-pass"})
    assert response.status_code == 401


def test_login_rejects_unknown_email(client):
    response = client.post("/auth/login", json={"email": "nobody@example.com", "password": PASSWORD})
    assert response.status_code == 401


def test_me_requires_a_token(client):
    assert client.get("/auth/me").status_code == 401


def test_me_rejects_a_fake_token(client):
    response = client.get("/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert response.status_code == 401