"""Auth input validation tests (no database required)."""

import pytest


@pytest.mark.asyncio
async def test_register_invalid_email(client):
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "not-an-email", "password": "password123", "full_name": "Test User"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_short_password(client):
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "user@example.com", "password": "short", "full_name": "Test User"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_invalid_payload(client):
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "bad-email", "password": "password123"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_google_auth_missing_token(client):
    response = await client.post("/api/v1/auth/google", json={"id_token": "abc"})
    assert response.status_code in {401, 422}
