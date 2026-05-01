from __future__ import annotations

import argparse
import asyncio
import json
import uuid
from pathlib import Path

from sqlalchemy import select

from src.database.session import async_session_factory
from src.models.users import User
from src.services.journal_entries import JournalEntryService
from src.services.search_evaluation import (
    DEFAULT_EVAL_FILE,
    evaluate_similarity_search,
    report_to_dict,
)

DEFAULT_USER_EMAIL = "owner@personaldiary.local"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Evaluate similarity search against the seeded diary eval set."
    )
    parser.add_argument(
        "--eval-file",
        type=Path,
        default=DEFAULT_EVAL_FILE,
        help="Path to the similarity search eval JSON file.",
    )
    parser.add_argument(
        "--k",
        type=int,
        default=3,
        help="Cutoff used for precision@k and recall@k.",
    )
    parser.add_argument(
        "--search-limit",
        type=int,
        default=50,
        help="Maximum number of results to fetch from the search function.",
    )
    parser.add_argument(
        "--user-id",
        type=uuid.UUID,
        default=None,
        help="Explicit user id to evaluate. If omitted, the user is resolved by email.",
    )
    parser.add_argument(
        "--user-email",
        type=str,
        default=DEFAULT_USER_EMAIL,
        help="Fallback email used to resolve the user id.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print the full evaluation report as JSON.",
    )
    return parser.parse_args()


async def _resolve_user_id(user_id: uuid.UUID | None, user_email: str) -> uuid.UUID:
    if user_id is not None:
        return user_id

    async with async_session_factory() as db:
        result = await db.execute(select(User.id).where(User.email == user_email))
        resolved = result.scalar_one_or_none()

    if resolved is None:
        raise SystemExit(
            f"Could not find a user with email {user_email!r}. "
            "Pass --user-id explicitly if needed."
        )

    return resolved


async def _main() -> None:
    args = parse_args()
    resolved_user_id = await _resolve_user_id(args.user_id, args.user_email)

    async with async_session_factory() as db:
        service = JournalEntryService(db)
        report = await evaluate_similarity_search(
            service=service,
            user_id=resolved_user_id,
            eval_file_path=args.eval_file,
            k=args.k,
            search_limit=args.search_limit,
        )

    if args.json:
        print(json.dumps(report_to_dict(report), indent=2, default=str))
        return

    print(f"Eval file: {report.eval_file}")
    print(f"User id: {report.user_id}")
    print(f"Queries: {report.query_count}")
    print(f"precision@{report.k}: {report.average_precision_at_k:.4f}")
    print(f"recall@{report.k}: {report.average_recall_at_k:.4f}")
    print(f"mrr: {report.mean_reciprocal_rank:.4f}")


if __name__ == "__main__":
    asyncio.run(_main())
