import pytest

from model_eval import SAMPLE, evaluate, hashing_encoder, ndcg, recall, reciprocal_rank, storage_mb


def test_metrics_by_hand() -> None:
    ranked = ["a", "b", "c", "d"]
    assert recall(ranked, {"b", "z"}, 2) == 0.5
    assert reciprocal_rank(ranked, {"c"}) == pytest.approx(1 / 3)
    assert reciprocal_rank(ranked, {"z"}) == 0.0
    assert ndcg(ranked, {"a"}, 3) == 1.0
    assert 0 < ndcg(ranked, {"b"}, 3) < 1


def test_larger_dimension_reduces_collisions() -> None:
    small = evaluate(hashing_encoder(2), SAMPLE)
    large = evaluate(hashing_encoder(512), SAMPLE)
    assert large.mrr >= small.mrr
    assert large.recall_at_k >= small.recall_at_k
    assert large.mrr > 0.9


def test_storage_estimate() -> None:
    assert storage_mb(1_000_000, 384) == pytest.approx(1536.0)
    assert storage_mb(1_000_000, 1024) / storage_mb(1_000_000, 384) == pytest.approx(1024 / 384)
