import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.security import verify_password
from src.models.users import User


@pytest.mark.asyncio
async def test_create_user_allows_unauthenticated_requests(client: AsyncClient):
    response = await client.post(
        "/user/",
        json={
            "name": "Unauthorized",
            "email": "unauthorized@example.com",
            "password": "password123",
        },
    )
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_create_user(
    client: AsyncClient,
    db_session: AsyncSession,
    auth_headers: dict[str, str],
):
    response = await client.post(
        "/user/",
        json={
            "name": "Test User",
            "email": "test@example.com",
            "password": "password123",
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test User"
    assert data["email"] == "test@example.com"
    assert "id" in data
    assert "password" not in data

    user = (
        await db_session.execute(select(User).where(User.email == "test@example.com"))
    ).scalar_one()
    assert user.name == "Test User"
    assert verify_password("password123", user.hashed_password)


@pytest.mark.asyncio
async def test_create_user_duplicate_email(
    client: AsyncClient,
    auth_headers: dict[str, str],
):
    await client.post(
        "/user/",
        json={
            "name": "User 1",
            "email": "duplicate@example.com",
            "password": "password123",
        },
        headers=auth_headers,
    )

    response = await client.post(
        "/user/",
        json={
            "name": "User 2",
            "email": "duplicate@example.com",
            "password": "password456",
        },
        headers=auth_headers,
    )
    assert response.status_code == 422
    assert response.json()["message"] == "User with this email already exists"


@pytest.mark.asyncio
async def test_get_user(client: AsyncClient, auth_headers: dict[str, str]):
    create_response = await client.post(
        "/user/",
        json={
            "name": "Get User",
            "email": "get@example.com",
            "password": "password123",
        },
        headers=auth_headers,
    )
    user_id = create_response.json()["id"]

    response = await client.get(f"/user/{user_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == user_id
    assert data["name"] == "Get User"
    assert data["email"] == "get@example.com"


@pytest.mark.asyncio
async def test_update_user(
    client: AsyncClient,
    db_session: AsyncSession,
    auth_headers: dict[str, str],
):
    create_response = await client.post(
        "/user/",
        json={
            "name": "Update User",
            "email": "update@example.com",
            "password": "password123",
        },
        headers=auth_headers,
    )
    user_id = create_response.json()["id"]

    response = await client.put(
        f"/user/{user_id}",
        json={
            "name": "Updated Name",
            "password": "newpassword456",
        },
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["email"] == "update@example.com"

    user = (
        await db_session.execute(select(User).where(User.id == user_id))
    ).scalar_one()
    assert verify_password("newpassword456", user.hashed_password)


@pytest.mark.asyncio
async def test_delete_user(
    client: AsyncClient,
    db_session: AsyncSession,
    auth_headers: dict[str, str],
):
    create_response = await client.post(
        "/user/",
        json={
            "name": "Delete User",
            "email": "delete@example.com",
            "password": "password123",
        },
        headers=auth_headers,
    )
    user_id = create_response.json()["id"]

    response = await client.delete(f"/user/{user_id}", headers=auth_headers)
    assert response.status_code == 204

    user = (
        await db_session.execute(select(User).where(User.id == user_id))
    ).scalar_one_or_none()
    assert user is None
