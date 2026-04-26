import uuid
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Query, status

from src.core.dependencies import CurrentUserDependency, DbSessionDependency
from src.core.exceptions import NotFoundException
from src.models.journal_entries import JournalCategory
from src.schemas.journal_entries import (
    JournalEntryCreate,
    JournalEntryListResponse,
    JournalEntryResponse,
)
from src.services.journal_entries import JournalEntryService

router = APIRouter(prefix="/journal-entry", tags=["journal-entries"])


@router.post(
    "/",
    response_model=JournalEntryResponse,
)
async def upsert_journal_entry(
    entry_in: JournalEntryCreate,
    current_user: CurrentUserDependency,
    db: DbSessionDependency,
) -> JournalEntryResponse:
    service = JournalEntryService(db)
    return await service.upsert_entry(user_id=current_user.id, entry_in=entry_in)


@router.get("/", response_model=JournalEntryListResponse)
async def list_journal_entries(
    current_user: CurrentUserDependency,
    db: DbSessionDependency,
    max_page_size: Annotated[int, Query(ge=1, le=10000, alias="maxPageSize")] = 20,
    cursor: Annotated[str | None, Query()] = None,
    category: Annotated[JournalCategory | None, Query()] = None,
    start_date: Annotated[date | None, Query(alias="startDate")] = None,
    end_date: Annotated[date | None, Query(alias="endDate")] = None,
) -> JournalEntryListResponse:
    service = JournalEntryService(db)
    items, next_cursor = await service.list_entries(
        user_id=current_user.id,
        limit=max_page_size,
        cursor=cursor,
        category=category,
        start_date=start_date,
        end_date=end_date,
    )
    return JournalEntryListResponse(items=items, next_cursor=next_cursor)


@router.get("/search", response_model=JournalEntryListResponse)
async def search_journal_entries(
    query: Annotated[str, Query(min_length=1)],
    current_user: CurrentUserDependency,
    db: DbSessionDependency,
) -> JournalEntryListResponse:
    service = JournalEntryService(db)
    items = await service.search_entries(
        user_id=current_user.id,
        query=query,
    )
    return JournalEntryListResponse(items=items)


@router.get("/{entry_id}/similar", response_model=JournalEntryListResponse)
async def get_similar_journal_entries(
    entry_id: uuid.UUID,
    current_user: CurrentUserDependency,
    db: DbSessionDependency,
    max_page_size: Annotated[int, Query(ge=1, le=100, alias="maxPageSize")] = 10,
) -> JournalEntryListResponse:
    service = JournalEntryService(db)
    items = await service.get_similar_entries(
        entry_id=entry_id,
        user_id=current_user.id,
        limit=max_page_size,
    )
    return JournalEntryListResponse(items=items)


@router.get("/{entry_id}", response_model=JournalEntryResponse)
async def get_journal_entry(
    entry_id: uuid.UUID,
    current_user: CurrentUserDependency,
    db: DbSessionDependency,
) -> JournalEntryResponse:
    service = JournalEntryService(db)
    entry = await service.get_entry(entry_id=entry_id, user_id=current_user.id)
    if not entry:
        raise NotFoundException(message="Journal entry not found")
    return entry


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_journal_entry(
    entry_id: uuid.UUID,
    current_user: CurrentUserDependency,
    db: DbSessionDependency,
) -> None:
    service = JournalEntryService(db)
    entry = await service.get_entry(entry_id=entry_id, user_id=current_user.id)
    if not entry:
        raise NotFoundException(message="Journal entry not found")

    await service.delete_entry(entry)
