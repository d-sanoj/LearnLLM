import numpy as np

from retrieve import DenseRetriever, embed, mmr

CORPUS = [
    "refunds are issued within five business days",
    "refunds are issued within five business days.",
    "Refunds are issued within five business days!",
    "refunds require the original receipt",
    "our office has a rooftop garden",
]


def test_plain_top_k_returns_duplicates() -> None:
    hits = DenseRetriever(CORPUS).search("refunds issued days", k=3)
    assert {h.index for h in hits} == {0, 1, 2}


def test_mmr_diversifies() -> None:
    hits = DenseRetriever(CORPUS).search("refunds issued days", k=2, lam=0.6)
    assert hits[0].index in {0, 1, 2}
    assert hits[1].index == 3


def test_lambda_one_equals_top_k() -> None:
    vecs = embed(CORPUS)
    q = embed(["refunds receipt"])[0]
    assert mmr(q, vecs, 3, lam=1.0) == list(np.argsort(-(vecs @ q))[:3])


def test_threshold_filters_unrelated() -> None:
    hits = DenseRetriever(CORPUS).search("quantum chromodynamics", k=3, min_score=0.2)
    assert hits == []
