from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Protocol

from sqlalchemy import text

if TYPE_CHECKING:
    from uuid import UUID

    from sqlalchemy.ext.asyncio import AsyncSession

DEFAULT_EVAL_FILE = (
    Path(__file__).resolve().parents[1]
    / "seeds"
    / "similarity_search_generic_evals.json"
)


def precision_at_k(results: list[str], relevant_ids: list[str], k: int) -> float:
    top_k = results[:k]
    hits = sum(1 for r in top_k if r in relevant_ids)
    return hits / k


def recall_at_k(results: list[str], relevant_ids: list[str], k: int) -> float:
    top_k = results[:k]
    hits = sum(1 for r in top_k if r in relevant_ids)
    return hits / len(relevant_ids)


def mrr(results: list[str], relevant_ids: list[str]) -> float:
    for i, r in enumerate(results, start=1):
        if r in relevant_ids:
            return 1 / i
    return 0


@dataclass(frozen=True)
class SimilaritySearchEvalText:
    date: str
    category: str
    text: str

    @property
    def lookup_key(self) -> tuple[str, str, str]:
        return self.date, self.category, self.text


@dataclass(frozen=True)
class SimilaritySearchEvalCase:
    id: str
    query: str
    relevant_texts: tuple[SimilaritySearchEvalText, ...]


@dataclass(frozen=True)
class SimilaritySearchEvalCaseResult:
    id: str
    query: str
    relevant_ids: tuple[str, ...]
    result_ids: tuple[str, ...]
    precision_at_k: float
    recall_at_k: float
    mrr: float


@dataclass(frozen=True)
class SimilaritySearchEvalReport:
    source_file: str
    eval_file: str
    user_id: str
    k: int
    query_count: int
    average_precision_at_k: float
    average_recall_at_k: float
    mean_reciprocal_rank: float
    cases: tuple[SimilaritySearchEvalCaseResult, ...]


class SearchEntriesService(Protocol):
    db: AsyncSession

    async def search_entries(
        self,
        user_id: UUID,
        query: str,
        limit: int = 50,
    ) -> list[Any]: ...


def _require_json_object(raw: object, error_message: str) -> dict[str, object]:
    if not isinstance(raw, dict):
        raise ValueError(error_message)
    return raw


def _require_string(
    payload: dict[str, object],
    key: str,
    error_message: str,
) -> str:
    value = payload.get(key)
    if not isinstance(value, str):
        raise ValueError(error_message)
    return value


def _parse_relevant_text(
    rel_item: object,
    *,
    rel_index: int,
    case_id: str,
) -> SimilaritySearchEvalText:
    payload = _require_json_object(
        rel_item,
        f"Relevant text {rel_index} in case {case_id} must be an object",
    )
    return SimilaritySearchEvalText(
        date=_require_string(
            payload,
            "date",
            f"Relevant text {rel_index} in case {case_id} is missing date",
        ),
        category=_require_string(
            payload,
            "category",
            f"Relevant text {rel_index} in case {case_id} is missing category",
        ),
        text=_require_string(
            payload,
            "text",
            f"Relevant text {rel_index} in case {case_id} is missing text",
        ),
    )


def _parse_eval_case(item: object, *, index: int) -> SimilaritySearchEvalCase:
    payload = _require_json_object(
        item,
        f"Eval case at index {index} must be an object",
    )
    case_id = _require_string(
        payload,
        "id",
        f"Eval case at index {index} is missing a string id",
    )
    query = _require_string(
        payload,
        "query",
        f"Eval case {case_id} is missing a string query",
    )

    relevant_texts = payload.get("relevant_texts")
    if not isinstance(relevant_texts, list):
        raise ValueError(f"Eval case {case_id} is missing a relevant_texts array")
    if len(relevant_texts) < 2:
        raise ValueError(f"Eval case {case_id} needs at least two relevant texts")

    parsed_relevant_texts = [
        _parse_relevant_text(rel_item, rel_index=rel_index, case_id=case_id)
        for rel_index, rel_item in enumerate(relevant_texts)
    ]
    return SimilaritySearchEvalCase(
        id=case_id,
        query=query,
        relevant_texts=tuple(parsed_relevant_texts),
    )


def load_similarity_search_eval_cases(
    eval_file_path: Path,
) -> tuple[str, list[SimilaritySearchEvalCase]]:
    raw = json.loads(eval_file_path.read_text(encoding="utf-8"))

    payload = _require_json_object(
        raw,
        f"Eval file must contain a JSON object: {eval_file_path}",
    )
    source_file = _require_string(
        payload,
        "source_file",
        f"Eval file missing string source_file: {eval_file_path}",
    )
    evals = payload.get("evals")
    if not isinstance(evals, list):
        raise ValueError(f"Eval file missing evals array: {eval_file_path}")
    cases = [_parse_eval_case(item, index=index) for index, item in enumerate(evals)]
    return source_file, cases


async def _build_entry_lookup(
    db: AsyncSession,
    user_id: UUID,
) -> dict[tuple[str, str, str], str]:
    result = await db.execute(
        text(
            """
            SELECT id, created_date, category, content
            FROM journal_entry
            WHERE user_id = :user_id
            """
        ),
        {"user_id": str(user_id)},
    )

    lookup: dict[tuple[str, str, str], str] = {}
    for row in result.mappings():
        category = row["category"]
        if hasattr(category, "value"):
            category = category.value

        lookup[(row["created_date"].isoformat(), str(category), row["content"])] = str(
            row["id"]
        )
    return lookup


async def evaluate_similarity_search(
    service: SearchEntriesService,
    user_id: UUID,
    eval_file_path: Path = DEFAULT_EVAL_FILE,
    k: int = 5,
    search_limit: int = 50,
) -> SimilaritySearchEvalReport:
    source_file, cases = load_similarity_search_eval_cases(eval_file_path)
    lookup = await _build_entry_lookup(service.db, user_id)

    case_results: list[SimilaritySearchEvalCaseResult] = []
    precision_total = 0.0
    recall_total = 0.0
    mrr_total = 0.0

    for case in cases:
        relevant_ids = []
        missing_texts = []
        for relevant in case.relevant_texts:
            lookup_key = relevant.lookup_key
            relevant_id = lookup.get(lookup_key)
            if relevant_id is None:
                missing_texts.append(lookup_key)
            else:
                relevant_ids.append(relevant_id)

        if missing_texts:
            missing_preview = ", ".join(
                f"{date}|{category}" for date, category, _ in missing_texts
            )
            raise ValueError(
                f"Could not resolve relevant entry ids for {case.id}: {missing_preview}"
            )

        results = await service.search_entries(
            user_id=user_id,
            query=case.query,
            limit=search_limit,
        )
        result_ids = [str(entry.id) for entry in results]

        precision = precision_at_k(result_ids, relevant_ids, k)
        recall = recall_at_k(result_ids, relevant_ids, k)
        reciprocal_rank = mrr(result_ids, relevant_ids)

        precision_total += precision
        recall_total += recall
        mrr_total += reciprocal_rank

        case_results.append(
            SimilaritySearchEvalCaseResult(
                id=case.id,
                query=case.query,
                relevant_ids=tuple(relevant_ids),
                result_ids=tuple(result_ids),
                precision_at_k=precision,
                recall_at_k=recall,
                mrr=reciprocal_rank,
            )
        )

    query_count = len(case_results)
    if query_count == 0:
        raise ValueError(f"No eval cases found in {eval_file_path}")

    return SimilaritySearchEvalReport(
        source_file=source_file,
        eval_file=str(eval_file_path),
        user_id=str(user_id),
        k=k,
        query_count=query_count,
        average_precision_at_k=precision_total / query_count,
        average_recall_at_k=recall_total / query_count,
        mean_reciprocal_rank=mrr_total / query_count,
        cases=tuple(case_results),
    )


def report_to_dict(report: SimilaritySearchEvalReport) -> dict[str, object]:
    return asdict(report)
