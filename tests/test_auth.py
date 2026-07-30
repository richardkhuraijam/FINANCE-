"""Authentication and RBAC endpoint tests."""

import pytest
from httpx import AsyncClient

REGISTER_PAYLOAD = {
    "email": "customer@example.com",
    "password": "SecurePass1",
    "full_name": "Test Customer",
    "consent_data_processing": True,
    "consent_ai_analysis": True,
}


def auth_header(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}


@pytest.mark.asyncio
async def test_register_success(client: AsyncClient) -> None:
    response = await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert data["expires_in"] > 0


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient) -> None:
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    response = await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    assert response.status_code == 409
    assert response.json()["code"] == "conflict"


@pytest.mark.asyncio
async def test_register_weak_password(client: AsyncClient) -> None:
    payload = {**REGISTER_PAYLOAD, "password": "short"}
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient) -> None:
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": REGISTER_PAYLOAD["email"], "password": REGISTER_PAYLOAD["password"]},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "WrongPass1"},
    )
    assert response.status_code == 401
    assert response.json()["code"] == "unauthorized"


@pytest.mark.asyncio
async def test_get_me_authenticated(client: AsyncClient, registered_user: dict) -> None:
    user = registered_user["user"]
    assert user["email"] == REGISTER_PAYLOAD["email"]
    assert user["role"] == "customer"


@pytest.mark.asyncio
async def test_get_me_unauthenticated(client: AsyncClient) -> None:
    response = await client.get("/api/v1/auth/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token_rotation(client: AsyncClient, registered_user: dict) -> None:
    old_refresh = registered_user["tokens"]["refresh_token"]
    response = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": old_refresh},
    )
    assert response.status_code == 200
    new_tokens = response.json()
    assert new_tokens["refresh_token"] != old_refresh

    retry = await client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
    assert retry.status_code == 401


@pytest.mark.asyncio
async def test_logout_revokes_refresh_token(client: AsyncClient, registered_user: dict) -> None:
    refresh = registered_user["tokens"]["refresh_token"]
    logout = await client.post("/api/v1/auth/logout", json={"refresh_token": refresh})
    assert logout.status_code == 200

    refresh_attempt = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert refresh_attempt.status_code == 401


@pytest.mark.asyncio
async def test_logout_all_revokes_sessions(client: AsyncClient, registered_user: dict) -> None:
    tokens = registered_user["tokens"]
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": REGISTER_PAYLOAD["email"], "password": REGISTER_PAYLOAD["password"]},
    )
    second_refresh = login.json()["refresh_token"]

    response = await client.post(
        "/api/v1/auth/logout-all",
        headers=auth_header(tokens["access_token"]),
    )
    assert response.status_code == 200

    for refresh in (tokens["refresh_token"], second_refresh):
        attempt = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
        assert attempt.status_code == 401


@pytest.mark.asyncio
async def test_list_users_forbidden_for_customer(
    client: AsyncClient, registered_user: dict
) -> None:
    response = await client.get(
        "/api/v1/users",
        headers=auth_header(registered_user["tokens"]["access_token"]),
    )
    assert response.status_code == 403
    assert response.json()["code"] == "forbidden"


@pytest.mark.asyncio
async def test_list_users_allowed_for_admin(
    client: AsyncClient, admin_tokens: dict, registered_user: dict
) -> None:
    response = await client.get(
        "/api/v1/users",
        headers=auth_header(admin_tokens["access_token"]),
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 2
    emails = {u["email"] for u in data["items"]}
    assert REGISTER_PAYLOAD["email"] in emails
    assert "admin@example.com" in emails


@pytest.mark.asyncio
async def test_admin_update_user_role(
    client: AsyncClient, admin_tokens: dict, registered_user: dict
) -> None:
    user_id = registered_user["user"]["id"]
    response = await client.patch(
        f"/api/v1/users/{user_id}/role",
        headers=auth_header(admin_tokens["access_token"]),
        json={"role": "staff"},
    )
    assert response.status_code == 200
    assert response.json()["role"] == "staff"
