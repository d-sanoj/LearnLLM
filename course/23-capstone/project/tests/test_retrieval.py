import pytest

from support_platform.db import Repository, create_schema, make_engine
from support_platform.ingest import IngestionService
from support_platform.retrieval import (
    HashingEmbedder,
    HybridRetriever,
    OverlapReranker,
    evaluate,
    normalised,
)
from support_platform.sample_data import HELP_CENTRE

GOLDEN = [
    ("How long until I get my money back?", "help/refunds.md"),
    ("I was billed twice for one order", "help/refunds.md"),
    ("What does E-1042 mean?", "help/errors.md"),
    ("my upload fails with E-2210", "help/errors.md"),
    ("How do I reset my password?", "help/account.md"),
    ("What is the price of the Pro plan?", "help/plans.md"),
    ("How can I cancel my subscription?", "help/plans.md"),
    ("Where is my parcel?", "help/shipping.md"),
    ("When will my order arrive?", "help/shipping.md"),
    ("The app keeps crashing", "help/app.md"),
]


def build(chroma: bool = False, reranker: bool = False) -> HybridRetriever:
    engine = make_engine("sqlite+pysqlite:///:memory:")
    create_schema(engine)
    retriever = HybridRetriever(
        HashingEmbedder(), OverlapReranker() if reranker else None, chroma=chroma
    )
    IngestionService(Repository(engine), retriever).ingest_all(HELP_CENTRE)
    return retriever


@pytest.fixture(scope="module")
def retriever() -> HybridRetriever:
    return build()


def test_normalisation_maps_synonyms() -> None:
    assert normalised("Where is my money?") == ["track", "refund"]


def test_hybrid_beats_or_matches_each_method(retriever: HybridRetriever) -> None:
    dense = evaluate(retriever, "acme", GOLDEN, mode="dense")
    bm25 = evaluate(retriever, "acme", GOLDEN, mode="bm25")
    hybrid = evaluate(retriever, "acme", GOLDEN, mode="hybrid")
    assert bm25["recall"] < 1.0  # paraphrases like "money back" have no keyword overlap
    assert hybrid["recall"] >= max(dense["recall"], bm25["recall"])
    assert hybrid["recall"] >= 0.9 and hybrid["mrr"] >= 0.8


def test_exact_terms_and_relevance(retriever: HybridRetriever) -> None:
    top = retriever.search("acme", "E-2210", k=1)[0]
    assert top.record.heading == "Error E-2210"
    unrelated = retriever.search("acme", "weather forecast in Paris", k=1)
    assert not unrelated or unrelated[0].relevance < 0.2
    assert retriever.search("acme", "refund timing", k=1)[0].relevance > 0.3


def test_tenant_isolation(retriever: HybridRetriever) -> None:
    hits = retriever.search("globex", "How long do refunds take?", k=5)
    assert hits and all(h.record.tenant == "globex" for h in hits)
    assert retriever.search("initech", "refunds") == []


def test_reranker_and_chroma_backends() -> None:
    reranked = build(reranker=True)
    assert evaluate(reranked, "acme", GOLDEN)["recall"] >= 0.9
    chroma = build(chroma=True)
    assert [h.record.id for h in chroma.search("acme", "reset password", k=2)] == [
        h.record.id for h in build().search("acme", "reset password", k=2)
    ]
    chroma.delete_document("acme", "help/account.md")
    assert all(
        h.record.source != "help/account.md" for h in chroma.search("acme", "reset password")
    )
