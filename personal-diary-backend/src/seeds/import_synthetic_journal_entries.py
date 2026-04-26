# ruff: noqa: E501

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import random
import uuid
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from src.models import users as _users  # noqa: F401
from src.models.journal_entries import JournalCategory, JournalEntry

TARGET_USER_ID = "348c93b6-9ff9-4304-91d8-33fbe8cb711b"
MIN_ENTRY_CHARACTERS = 150
LOCAL_TIMEZONE = ZoneInfo("Asia/Kolkata")
DATA_FILE = Path(__file__).with_name("data.json")
DEFAULT_RANDOM_SEED = "personal-diary-seed-v1"

TIME_WINDOWS_BY_CATEGORY = {
    JournalCategory.DAILY_LOG: (time(20, 15), time(23, 20)),
    JournalCategory.WORK: (time(10, 0), time(18, 45)),
    JournalCategory.FINANCE: (time(18, 0), time(21, 15)),
    JournalCategory.IDEAS: (time(19, 0), time(23, 10)),
    JournalCategory.OTHER: (time(16, 30), time(22, 30)),
}

MIN_LENGTH_SUFFIX = {
    JournalCategory.DAILY_LOG: (
        "Writing this down helps the day feel clearer, and it also makes the broader pattern across the month easier to notice."
    ),
    JournalCategory.WORK: (
        "I want future me to remember both the technical detail and the emotional texture behind this stretch of work."
    ),
    JournalCategory.FINANCE: (
        "This is exactly the kind of money note I want to connect back to routine, food choices, and long-term discipline."
    ),
    JournalCategory.IDEAS: (
        "Even when the idea is rough, capturing it now gives me something real to search, revisit, and refine later."
    ),
    JournalCategory.OTHER: (
        "These personal notes matter because they keep the diary grounded in real life instead of only productivity or goals."
    ),
}


@dataclass(frozen=True)
class SyntheticJournalEntry:
    created_date: date
    created_at: datetime
    category: JournalCategory
    content: str


def build_synthetic_entries(
    end_date: date | None = None,
    days: int | None = None,
    data_file: Path = DATA_FILE,
    random_seed: str = DEFAULT_RANDOM_SEED,
) -> list[SyntheticJournalEntry]:
    raw_days = _load_seed_days(data_file)

    if not raw_days:
        raise SystemExit(f"No seed days found in {data_file}")

    selected_days = raw_days
    if end_date is not None:
        selected_days = [
            day_item for day_item in selected_days if day_item["date"] <= end_date
        ]

    if days is not None:
        if days < 1:
            raise ValueError("days must be greater than 0")
        selected_days = selected_days[-days:]

    if not selected_days:
        raise SystemExit("No seed entries matched the selected date window.")

    entries: list[SyntheticJournalEntry] = []
    for day_item in selected_days:
        current_date = day_item["date"]
        for entry_item in day_item["entries"]:
            category = JournalCategory(entry_item["category"])
            content = _ensure_min_length(category, entry_item["text"])
            created_at = _build_random_created_at(
                current_date=current_date,
                category=category,
                content=content,
                random_seed=random_seed,
            )
            entries.append(
                SyntheticJournalEntry(
                    created_date=current_date,
                    created_at=created_at,
                    category=category,
                    content=content,
                )
            )

    entries.sort(key=lambda item: (item.created_at, item.category.value))
    return entries


def _load_seed_days(data_file: Path) -> list[dict[str, object]]:
    if not data_file.exists():
        raise SystemExit(f"Seed data file not found: {data_file}")

    raw_text = data_file.read_text(encoding="utf-8")
    json_text = _strip_json_comments(raw_text)

    try:
        payload = json.loads(json_text)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid seed data JSON in {data_file}: {exc}") from exc

    if not isinstance(payload, list):
        raise SystemExit(f"Seed data root must be a list in {data_file}")

    parsed_days = [
        _parse_day_item(day_index=day_index, day_item=day_item)
        for day_index, day_item in enumerate(payload)
    ]

    parsed_days.sort(key=lambda item: item["date"])
    return parsed_days


def _parse_day_item(day_index: int, day_item: object) -> dict[str, object]:
    if not isinstance(day_item, dict):
        raise SystemExit(f"Day item at index {day_index} must be an object.")

    raw_date = day_item.get("date")
    raw_entries = day_item.get("entries")
    if not isinstance(raw_date, str):
        raise SystemExit(f"Day item at index {day_index} is missing a string date.")
    if not isinstance(raw_entries, list):
        raise SystemExit(f"Day item for {raw_date} must contain an entries list.")

    return {
        "date": date.fromisoformat(raw_date),
        "entries": _parse_entries_for_day(raw_date=raw_date, raw_entries=raw_entries),
    }


def _parse_entries_for_day(
    raw_date: str,
    raw_entries: list[object],
) -> list[dict[str, str]]:
    parsed_entries: list[dict[str, str]] = []
    seen_categories: set[str] = set()

    for entry_index, entry_item in enumerate(raw_entries):
        parsed_entry = _parse_entry_item(
            raw_date=raw_date,
            entry_index=entry_index,
            entry_item=entry_item,
        )
        raw_category = parsed_entry["category"]
        if raw_category in seen_categories:
            raise SystemExit(
                f"Duplicate category '{raw_category}' found on {raw_date}. "
                "The journal table only allows one entry per category per day."
            )
        seen_categories.add(raw_category)
        parsed_entries.append(parsed_entry)

    return parsed_entries


def _parse_entry_item(
    raw_date: str,
    entry_index: int,
    entry_item: object,
) -> dict[str, str]:
    if not isinstance(entry_item, dict):
        raise SystemExit(f"Entry {entry_index} on {raw_date} must be an object.")

    raw_category = entry_item.get("category")
    raw_text_value = entry_item.get("text")
    if not isinstance(raw_category, str):
        raise SystemExit(
            f"Entry {entry_index} on {raw_date} is missing a string category."
        )
    if not isinstance(raw_text_value, str):
        raise SystemExit(f"Entry {entry_index} on {raw_date} is missing a string text.")

    try:
        JournalCategory(raw_category)
    except ValueError as exc:
        raise SystemExit(
            f"Unsupported category '{raw_category}' on {raw_date}."
        ) from exc

    return {
        "category": raw_category,
        "text": raw_text_value.strip(),
    }


def _strip_json_comments(raw_text: str) -> str:
    cleaned_lines: list[str] = []
    for line in raw_text.splitlines():
        if line.lstrip().startswith("//"):
            continue
        cleaned_lines.append(line)
    return "\n".join(cleaned_lines)


def _build_random_created_at(
    current_date: date,
    category: JournalCategory,
    content: str,
    random_seed: str,
) -> datetime:
    start_time, end_time = TIME_WINDOWS_BY_CATEGORY[category]
    start_minutes = start_time.hour * 60 + start_time.minute
    end_minutes = end_time.hour * 60 + end_time.minute

    entry_seed = f"{random_seed}|{current_date.isoformat()}|{category.value}|{content}"
    rng = random.Random(entry_seed)
    minute_of_day = rng.randint(start_minutes, end_minutes)
    second = rng.randint(0, 59)
    entry_time = time(minute_of_day // 60, minute_of_day % 60, second)
    return datetime.combine(current_date, entry_time, tzinfo=LOCAL_TIMEZONE)


def _ensure_min_length(category: JournalCategory, content: str) -> str:
    normalized = " ".join(content.split())
    if len(normalized) >= MIN_ENTRY_CHARACTERS:
        return normalized
    return f"{normalized} {MIN_LENGTH_SUFFIX[category]}"


def _load_env_file(env_path: str = ".env") -> dict[str, str]:
    values: dict[str, str] = {}
    if not os.path.exists(env_path):
        return values

    with open(env_path, encoding="utf-8") as env_file:
        for raw_line in env_file:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()

    return values


def _get_database_url() -> str:
    explicit_database_url = os.environ.get("SQLALCHEMY_DATABASE_URI") or os.environ.get(
        "DATABASE_URL"
    )
    if explicit_database_url:
        return explicit_database_url

    env_values = _load_env_file()
    postgres_server = os.environ.get("POSTGRES_SERVER") or env_values.get(
        "POSTGRES_SERVER"
    )
    postgres_user = os.environ.get("POSTGRES_USER") or env_values.get("POSTGRES_USER")
    postgres_password = os.environ.get("POSTGRES_PASSWORD") or env_values.get(
        "POSTGRES_PASSWORD"
    )
    postgres_db = os.environ.get("POSTGRES_DB") or env_values.get("POSTGRES_DB")
    postgres_port = os.environ.get("POSTGRES_PORT") or env_values.get(
        "POSTGRES_PORT", "5432"
    )

    missing = [
        name
        for name, value in (
            ("POSTGRES_SERVER", postgres_server),
            ("POSTGRES_USER", postgres_user),
            ("POSTGRES_PASSWORD", postgres_password),
            ("POSTGRES_DB", postgres_db),
        )
        if not value
    ]
    if missing:
        raise SystemExit(
            f"Missing database configuration for seed script: {', '.join(missing)}"
        )

    return (
        "postgresql+asyncpg://"
        f"{postgres_user}:{postgres_password}@{postgres_server}:{postgres_port}/"
        f"{postgres_db}"
    )


async def seed_entries(
    user_id: uuid.UUID,
    end_date: date | None = None,
    days: int | None = None,
    data_file: Path = DATA_FILE,
    random_seed: str = DEFAULT_RANDOM_SEED,
) -> tuple[int, int, int]:
    entries = build_synthetic_entries(
        end_date=end_date,
        days=days,
        data_file=data_file,
        random_seed=random_seed,
    )
    existing_start = min(entry.created_date for entry in entries)
    existing_end = max(entry.created_date for entry in entries)

    engine = create_async_engine(_get_database_url(), echo=False)
    async_session_factory = sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with async_session_factory() as session:
        try:
            existing_result = await session.execute(
                select(JournalEntry).where(
                    JournalEntry.user_id == user_id,
                    JournalEntry.created_date >= existing_start,
                    JournalEntry.created_date <= existing_end,
                )
            )
            existing_entries = {
                (entry.created_date, entry.category): entry
                for entry in existing_result.scalars().all()
            }

            created_count = 0
            updated_count = 0
            unchanged_count = 0

            for entry in entries:
                key = (entry.created_date, entry.category)
                existing = existing_entries.get(key)
                content_hash = hashlib.sha256(entry.content.encode("utf-8")).hexdigest()
                updated_at = entry.created_at + timedelta(minutes=35)

                if existing is None:
                    session.add(
                        JournalEntry(
                            user_id=user_id,
                            content=entry.content,
                            category=entry.category,
                            content_hash=content_hash,
                            last_embedded_hash=None,
                            needs_embedding=True,
                            embedding=None,
                            created_at=entry.created_at,
                            created_date=entry.created_date,
                            updated_at=updated_at,
                        )
                    )
                    created_count += 1
                    continue

                if (
                    existing.content == entry.content
                    and existing.created_at == entry.created_at
                    and existing.updated_at == updated_at
                ):
                    unchanged_count += 1
                    continue

                existing.content = entry.content
                existing.category = entry.category
                existing.content_hash = content_hash
                existing.last_embedded_hash = None
                existing.needs_embedding = True
                existing.embedding = None
                existing.created_at = entry.created_at
                existing.created_date = entry.created_date
                existing.updated_at = updated_at
                session.add(existing)
                updated_count += 1

            await session.commit()
        except (OSError, PermissionError, SQLAlchemyError) as exc:
            await session.rollback()
            raise SystemExit(
                "Failed to connect to or write to the database for the seed script. "
                f"Resolved database URL: {_get_database_url()}. "
                f"Original error: {type(exc).__name__}: {exc}"
            ) from exc

    await engine.dispose()

    return created_count, updated_count, unchanged_count


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Load journal seed data from data.json and insert it."
    )
    parser.add_argument(
        "--days",
        type=int,
        default=None,
        help="Optional number of trailing days from data.json to insert.",
    )
    parser.add_argument(
        "--end-date",
        type=date.fromisoformat,
        default=None,
        help="Optional end date in YYYY-MM-DD format for filtering loaded data.",
    )
    parser.add_argument(
        "--data-file",
        type=Path,
        default=DATA_FILE,
        help="Path to the JSON/JSONC seed data file.",
    )
    parser.add_argument(
        "--random-seed",
        type=str,
        default=DEFAULT_RANDOM_SEED,
        help="Seed used to generate stable random timestamps.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview the loaded entries without inserting them.",
    )
    return parser.parse_args()


def _print_preview(entries: list[SyntheticJournalEntry]) -> None:
    counts = Counter(entry.category.value for entry in entries)
    unique_days = len({entry.created_date for entry in entries})

    print(f"Prepared {len(entries)} entries across {unique_days} days.")
    for category, count in sorted(counts.items()):
        print(f"- {category}: {count}")

    print("\nSample entries:\n")
    for entry in entries[:5]:
        preview = entry.content[:160]
        if len(entry.content) > 160:
            preview = f"{preview}..."
        print(
            f"{entry.created_date.isoformat()} {entry.created_at.timetz().isoformat()} "
            f"| {entry.category.value}"
        )
        print(preview)
        print()


def _load_target_user_id() -> uuid.UUID:
    try:
        return uuid.UUID(TARGET_USER_ID)
    except ValueError as exc:
        raise SystemExit(
            "Set TARGET_USER_ID inside src/seeds/import_synthetic_journal_entries.py before running the insert."
        ) from exc


async def _main() -> None:
    args = parse_args()
    entries = build_synthetic_entries(
        end_date=args.end_date,
        days=args.days,
        data_file=args.data_file,
        random_seed=args.random_seed,
    )

    if args.dry_run:
        _print_preview(entries)
        return

    user_id = _load_target_user_id()
    created_count, updated_count, unchanged_count = await seed_entries(
        user_id=user_id,
        end_date=args.end_date,
        days=args.days,
        data_file=args.data_file,
        random_seed=args.random_seed,
    )
    print(
        "Synthetic journal seed complete: "
        f"created={created_count}, updated={updated_count}, unchanged={unchanged_count}"
    )


if __name__ == "__main__":
    asyncio.run(_main())
