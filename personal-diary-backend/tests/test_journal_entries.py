import uuid
from datetime import UTC, datetime, timedelta
from math import sqrt

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.security import get_password_hash
from src.models.journal_entries import JournalEntry
from src.models.users import User
from src.services import journal_entries as journal_entries_service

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


@pytest.mark.asyncio
async def test_search_entries_filters_by_similarity_threshold(
    client: AsyncClient,
    auth_headers: dict[str, str],
    db_session: AsyncSession,
    monkeypatch: pytest.MonkeyPatch,
):
    class FakeEmbeddingProvider:
        async def generate_embeddings(self, contents: list[str]) -> list[list[float]]:
            return [[1.0] + ([0.0] * 1535) for _ in contents]

    monkeypatch.setattr(
        journal_entries_service,
        "get_embedding_provider",
        lambda: FakeEmbeddingProvider(),
    )

    payloads = [
        {"content": "Shipped the search feature today", "category": "work"},
        {"content": "Recent but weak match", "category": "ideas"},
        {"content": "Old note about shipping the same feature", "category": "finance"},
    ]

    created_entries = []
    for payload in payloads:
        response = await client.post(
            "/journal-entry/",
            json=payload,
            headers=auth_headers,
        )
        assert response.status_code == 200
        created_entries.append(response.json())

    result = await db_session.execute(
        select(JournalEntry).where(
            JournalEntry.id.in_([uuid.UUID(entry["id"]) for entry in created_entries])
        )
    )
    entries_by_id = {str(entry.id): entry for entry in result.scalars().all()}

    recent_good = entries_by_id[created_entries[0]["id"]]
    recent_weak = entries_by_id[created_entries[1]["id"]]
    old_perfect = entries_by_id[created_entries[2]["id"]]

    now = datetime.now(UTC)

    # This setup proves the current flow:
    # 1. rank by semantic similarity with an exact-phrase keyword boost
    # 2. normalize semantic similarity values and filter by provider threshold
    recent_good.embedding = [0.95, 0.31224989991992] + ([0.0] * 1534)
    recent_good.created_at = now - timedelta(hours=2)

    recent_weak.embedding = [0.85, 0.526782687642637] + ([0.0] * 1534)
    recent_weak.created_at = now - timedelta(hours=1)

    old_perfect.embedding = [1.0] + ([0.0] * 1535)
    old_perfect.created_at = now - timedelta(days=30)

    await db_session.commit()

    response = await client.get(
        "/journal-entry/search",
        params={"query": "search feature"},
        headers=auth_headers,
    )
    assert response.status_code == 200

    ordered_ids = [item["id"] for item in response.json()["items"]]
    assert ordered_ids == [
        created_entries[0]["id"],
        created_entries[2]["id"],
    ]


@pytest.mark.asyncio
async def test_get_similar_entries_excludes_current_and_applies_light_recency_weighting(
    client: AsyncClient,
    auth_headers: dict[str, str],
    db_session: AsyncSession,
):
    payloads = [
        {"content": "Current note about semantic search", "category": "other"},
        {"content": "Older close match for semantic search", "category": "ideas"},
        {"content": "Recent close match for semantic search", "category": "work"},
        {"content": "Unrelated finance note", "category": "finance"},
    ]

    created_entries = []
    for payload in payloads:
        response = await client.post(
            "/journal-entry/",
            json=payload,
            headers=auth_headers,
        )
        assert response.status_code == 200
        created_entries.append(response.json())

    result = await db_session.execute(
        select(JournalEntry).where(
            JournalEntry.id.in_([uuid.UUID(entry["id"]) for entry in created_entries])
        )
    )
    entries_by_id = {str(entry.id): entry for entry in result.scalars().all()}

    current_entry = entries_by_id[created_entries[0]["id"]]
    older_close_match = entries_by_id[created_entries[1]["id"]]
    recent_close_match = entries_by_id[created_entries[2]["id"]]
    unrelated_entry = entries_by_id[created_entries[3]["id"]]

    def build_unit_vector(x_axis_similarity: float) -> list[float]:
        return [x_axis_similarity, sqrt(1 - (x_axis_similarity**2))] + ([0.0] * 1534)

    now = datetime.now(UTC)
    current_entry.embedding = [1.0] + ([0.0] * 1535)
    current_entry.created_at = now - timedelta(days=7)

    older_close_match.embedding = build_unit_vector(0.994)
    older_close_match.created_at = now - timedelta(days=60)

    recent_close_match.embedding = build_unit_vector(0.988)
    recent_close_match.created_at = now - timedelta(hours=1)

    unrelated_entry.embedding = build_unit_vector(0.2)
    unrelated_entry.created_at = now - timedelta(minutes=30)

    await db_session.commit()

    response = await client.get(
        f"/journal-entry/{created_entries[0]['id']}/similar",
        headers=auth_headers,
    )
    assert response.status_code == 200

    ordered_ids = [item["id"] for item in response.json()["items"]]
    assert ordered_ids == [
        created_entries[2]["id"],
        created_entries[1]["id"],
        created_entries[3]["id"],
    ]
    assert created_entries[0]["id"] not in ordered_ids
