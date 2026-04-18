import pytest

from metrics import (
    alphabetical_retriever,
    compare,
    evaluate,
    hit,
    load_golden,
    mrr,
    ndcg_at_k,
    overlap_retriever,
    precision_at_k,
    recall_at_k,
)

RANKED = ["d3", "d1", "d7", "d2"]


def test_metrics_by_hand() -> None:
    rel = {"d1", "d2"}
    assert recall_at_k(RANKED, rel, 3) == 0.5
    assert precision_at_k(RANKED, rel, 2) == 0.5
    assert hit(RANKED, rel, 1) == 0.0
    assert mrr(RANKED, rel) == 0.5
    assert ndcg_at_k(["d1", "d2"], rel, 2) == pytest.approx(1.0)
    assert 0 < ndcg_at_k(RANKED, rel, 4) < 1


def test_golden_file_loads() -> None:
    golden = load_golden()
    assert len(golden) == 6
    assert all(row["relevant"] for row in golden)


def test_overlap_retriever_is_good_and_wins_comparison() -> None:
    golden = load_golden()
    report = evaluate(overlap_retriever, golden, k=3)
    assert report.hit_rate == 1.0
    assert report.mrr > 0.8
    delta = compare(alphabetical_retriever, overlap_retriever, golden)
    assert all(v > 0 for v in delta.values())
