from src.services.search_evaluation import (
    DEFAULT_EVAL_FILE,
    load_similarity_search_eval_cases,
    mrr,
    precision_at_k,
    recall_at_k,
)


def test_similarity_search_eval_fixture_has_three_relevant_texts_per_query():
    source_file, cases = load_similarity_search_eval_cases(DEFAULT_EVAL_FILE)

    assert source_file == "src/seeds/data.json"
    assert len(cases) == 50
    assert all(len(case.relevant_texts) == 3 for case in cases)


def test_precision_recall_and_mrr_helpers():
    results = ["a", "b", "c", "d"]
    relevant_ids = ["b", "d"]

    assert precision_at_k(results, relevant_ids, 3) == 1 / 3
    assert recall_at_k(results, relevant_ids, 3) == 1 / 2
    assert mrr(results, relevant_ids) == 1 / 2
