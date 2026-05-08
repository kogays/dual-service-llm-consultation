import pytest


@pytest.mark.asyncio
async def test_auth_flow(client):
    # регистрация
    resp = await client.post(
        "/auth/register",
        json={"email": "test@test.com", "password": "123456"},
    )
    assert resp.status_code == 201
    token = resp.json()["access_token"]

    # логин
    resp = await client.post(
        "/auth/login",
        data={"username": "test@test.com", "password": "123456"},
    )
    assert resp.status_code == 200
    token = resp.json()["access_token"]

    # /me
    resp = await client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()

    assert data["email"] == "test@test.com"
    assert data["role"] == "user"