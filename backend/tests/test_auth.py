"""Focused authentication, token refresh, and user profile integration tests."""

import pytest


def test_user_registration(client):
    """Verify student account registration and JWT issuance."""
    payload = {
        "email": "student1@example.com",
        "password": "Password123!",
        "full_name": "Alice Sharma",
        "target_role": "Backend Engineer",
        "college": "IIT Bombay",
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201, response.text
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "student1@example.com"
    assert data["user"]["full_name"] == "Alice Sharma"
    assert data["user"]["target_role"] == "Backend Engineer"


def test_duplicate_registration_rejected(client):
    """Verify that registering an existing email returns 400."""
    payload = {
        "email": "student1@example.com",
        "password": "AnotherPassword123!",
        "full_name": "Duplicate Alice",
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_login_success(client):
    """Verify login with correct credentials returns tokens."""
    payload = {
        "email": "student1@example.com",
        "password": "Password123!",
    }
    response = client.post("/api/v1/auth/login", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["user"]["email"] == "student1@example.com"


def test_login_invalid_password(client):
    """Verify login fails with incorrect password."""
    payload = {
        "email": "student1@example.com",
        "password": "WrongPassword!",
    }
    response = client.post("/api/v1/auth/login", json=payload)
    assert response.status_code == 401
    assert "Invalid email or password" in response.json()["detail"]


def test_refresh_token(client):
    """Verify exchange of refresh token for fresh access token."""
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "student1@example.com", "password": "Password123!"},
    )
    refresh_token = login_res.json()["refresh_token"]

    refresh_res = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh_res.status_code == 200
    data = refresh_res.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_get_current_user_profile(client):
    """Verify /me and /users/profile routes for authenticated user."""
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "student1@example.com", "password": "Password123!"},
    )
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # /auth/me
    me_res = client.get("/api/v1/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "student1@example.com"

    # /users/profile
    prof_res = client.get("/api/v1/users/profile", headers=headers)
    assert prof_res.status_code == 200
    assert prof_res.json()["college"] == "IIT Bombay"


def test_update_user_profile(client):
    """Verify PUT /users/profile modifies student target role and bio."""
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "student1@example.com", "password": "Password123!"},
    )
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    update_payload = {
        "target_role": "Distributed Systems Engineer",
        "bio": "Passionate about high-throughput database systems.",
    }
    put_res = client.put("/api/v1/users/profile", json=update_payload, headers=headers)
    assert put_res.status_code == 200
    data = put_res.json()
    assert data["target_role"] == "Distributed Systems Engineer"
    assert data["bio"] == "Passionate about high-throughput database systems."


def test_unauthorized_access_rejected(client):
    """Verify protected endpoints reject requests without valid Bearer token."""
    res = client.get("/api/v1/users/profile")
    assert res.status_code == 401
