import pytest


@pytest.mark.asyncio
async def test_register_duplicate(client):
    payload = {"email": "dup@test.com", "password": "123"}

    await client.post("/auth/register", json=payload)
    resp = await client.post("/auth/register", json=payload)

    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post(
        "/auth/register",
        json={"email": "user@test.com", "password": "123"},
    )

    resp = await client.post(
        "/auth/login",
        data={"username": "user@test.com", "password": "wrong"},
    )

    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me_without_token(client):
    resp = await client.get("/auth/me")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me_invalid_token(client):
    resp = await client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalidtoken"},
    )
    assert resp.status_code == 401