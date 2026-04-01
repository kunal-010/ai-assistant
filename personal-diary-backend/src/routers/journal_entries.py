import uuid
from datetime import date

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.auth import get_current_user
from src.core.exceptions import NotFoundException
from src.database.session import get_db
from src.models.journal_entries import JournalCategory
from src.models.users import User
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
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> JournalEntryResponse:
    service = JournalEntryService(db)
    return await service.upsert_entry(user_id=current_user.id, entry_in=entry_in)


@router.get("/", response_model=JournalEntryListResponse)
async def list_journal_entries(
    max_page_size: int = Query(default=20, ge=1, le=10000, alias="maxPageSize"),
    cursor: str | None = Query(default=None),
    category: JournalCategory | None = Query(default=None),
    start_date: date | None = Query(default=None, alias="startDate"),
    end_date: date | None = Query(default=None, alias="endDate"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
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


@router.get("/{entry_id}", response_model=JournalEntryResponse)
async def get_journal_entry(
    entry_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> JournalEntryResponse:
    service = JournalEntryService(db)
    entry = await service.get_entry(entry_id=entry_id, user_id=current_user.id)
    if not entry:
        raise NotFoundException(message="Journal entry not found")
    return entry

@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_journal_entry(
    entry_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    service = JournalEntryService(db)
    entry = await service.get_entry(entry_id=entry_id, user_id=current_user.id)
    if not entry:
        raise NotFoundException(message="Journal entry not found")

    await service.delete_entry(entry)
