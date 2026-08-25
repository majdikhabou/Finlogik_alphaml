import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.database import init_db

init_db()
client = TestClient(app)

def test_register_and_login_flow():
    email = "testuser1@alphaml.com"
    username = "testuser1"
    password = "password123"

    # 1. Register
    reg_resp = client.post("/api/auth/register", json={
        "username": username,
        "email": email,
        "password": password
    })
    assert reg_resp.status_code in [201, 400], reg_resp.text
    if reg_resp.status_code == 201:
        user_data = reg_resp.json()
        assert user_data["email"] == email
        assert user_data["username"] == username
        assert "password_hash" not in user_data

    # 2. Login valid
    login_resp = client.post("/api/auth/login", json={
        "email": email,
        "password": password
    })
    assert login_resp.status_code == 200, login_resp.text
    token_data = login_resp.json()
    assert "access_token" in token_data
    token = token_data["access_token"]

    # 3. Get /auth/me
    me_resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == email

    # 4. Logout
    logout_resp = client.post("/api/auth/logout", headers={"Authorization": f"Bearer {token}"})
    assert logout_resp.status_code == 200

def test_create_and_get_all_users():
    # Test POST /api/users
    email = "newuser_api@alphaml.com"
    resp = client.post("/api/users", json={
        "username": "newuser_api",
        "email": email,
        "password": "password123"
    })
    assert resp.status_code in [201, 400]

    # Test GET /api/users
    get_resp = client.get("/api/users")
    assert get_resp.status_code == 200
    users_list = get_resp.json()
    assert isinstance(users_list, list)
    assert len(users_list) > 0
    first_user = users_list[0]
    assert "id" in first_user
    assert "username" in first_user
    assert "email" in first_user
    assert "password_hash" in first_user

def test_invalid_login():
    resp = client.post("/api/auth/login", json={
        "email": "nonexistent@alphaml.com",
        "password": "wrongpassword"
    })
    assert resp.status_code == 401

def test_unauthorized_history_access():
    resp = client.get("/api/history")
    assert resp.status_code == 401
