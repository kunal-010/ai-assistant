import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.security import get_password_hash
from src.models.users import User

AUTH_PASSWORD = "password123"


@pytest.mark.asyncio
async def test_journal_entries_routes_require_auth(client: AsyncClient):
    response = await client.post(
        "/journal-entry/",
        json={"content": "test", "category": "ideas"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_journal_entry(client: AsyncClient, auth_headers: dict[str, str]):
    response = await client.post(
        "/journal-entry/",
        json={"content": "Today I shipped a feature", "category": "work"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["content"] == "Today I shipped a feature"
    assert data["category"] == "work"
    assert "id" in data
    assert "user_id" in data


@pytest.mark.asyncio
async def test_one_entry_per_day_per_category(
    client: AsyncClient,
    auth_headers: dict[str, str],
):
    first = await client.post(
        "/journal-entry/",
        json={"content": "First finance note", "category": "finance"},
        headers=auth_headers,
    )
    assert first.status_code == 200

    second = await client.post(
        "/journal-entry/",
        json={"content": "Second finance note", "category": "finance"},
        headers=auth_headers,
    )
    assert second.status_code == 422
    assert (
        second.json()["message"]
        == "Only one journal entry per day per category is allowed"
    )

@pytest.mark.asyncio
async def test_upsert_entry_with_id(
    client: AsyncClient,
    auth_headers: dict[str, str],
):
    first = await client.post(
        "/journal-entry/",
        json={"content": "First ideas note", "category": "ideas"},
        headers=auth_headers,
    )
    assert first.status_code == 200
    entry_id = first.json()["id"]

    second = await client.post(
        "/journal-entry/",
        json={"id": entry_id, "content": "Updated ideas note", "category": "ideas"},
        headers=auth_headers,
    )
    assert second.status_code == 200
    assert second.json()["id"] == entry_id
    assert second.json()["content"] == "Updated ideas note"


@pytest.mark.asyncio
async def test_user_isolation_get(
    client: AsyncClient,
    db_session: AsyncSession,
    auth_headers: dict[str, str],
):
    create_response = await client.post(
        "/journal-entry/",
        json={"content": "Private idea", "category": "ideas"},
        headers=auth_headers,
    )
    assert create_response.status_code == 200
    entry_id = create_response.json()["id"]

    second_user = User(
        id=uuid.uuid4(),
        name="Second User",
        email=f"other-{uuid.uuid4()}@example.com",
        hashed_password=get_password_hash(AUTH_PASSWORD),
    )
    db_session.add(second_user)
    await db_session.commit()

    login_response = await client.post(
        "/auth/login",
        data={"username": second_user.email, "password": AUTH_PASSWORD},
    )
    assert login_response.status_code == 200
    other_headers = {"Authorization": f"Bearer {login_response.json()['access_token']}"}

    get_response = await client.get(
        f"/journal-entry/{entry_id}",
        headers=other_headers,
    )
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_list_journal_entries_cursor_pagination(
    client: AsyncClient,
    auth_headers: dict[str, str],
):
    payloads = [
        {"content": "Daily log", "category": "daily log"},
        {"content": "Finance log", "category": "finance"},
        {"content": "Ideas log", "category": "ideas"},
    ]

    for payload in payloads:
        response = await client.post(
            "/journal-entry/",
            json=payload,
            headers=auth_headers,
        )
        assert response.status_code == 200

    first_page = await client.get(
        "/journal-entry/?maxPageSize=2",
        headers=auth_headers,
    )
    assert first_page.status_code == 200
    first_data = first_page.json()
    assert len(first_data["items"]) == 2
    assert first_data["next_cursor"] is not None

    second_page = await client.get(
        f"/journal-entry/?maxPageSize=2&cursor={first_data['next_cursor']}",
        headers=auth_headers,
    )
    assert second_page.status_code == 200
    second_data = second_page.json()
    assert len(second_data["items"]) == 1


@pytest.mark.asyncio
async def test_delete_journal_entry(client: AsyncClient, auth_headers: dict[str, str]):
    create_response = await client.post(
        "/journal-entry/",
        json={"content": "Delete this", "category": "ideas"},
        headers=auth_headers,
    )
    assert create_response.status_code == 200
    entry_id = create_response.json()["id"]

    delete_response = await client.delete(
        f"/journal-entry/{entry_id}",
        headers=auth_headers,
    )
    assert delete_response.status_code == 204

    get_response = await client.get(
        f"/journal-entry/{entry_id}",
        headers=auth_headers,
    )
    assert get_response.status_code == 404
