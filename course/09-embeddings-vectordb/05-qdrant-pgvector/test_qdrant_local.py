import pytest

from qdrant_local import Doc, QdrantStore


@pytest.fixture
def store() -> QdrantStore:
    s = QdrantStore()
    docs = [Doc(i, f"vector search note number {i}", "en", 2015 + i) for i in range(1, 9)]
    docs.append(Doc(100, "completely unrelated cooking recipe", "de", 2024))
    s.upsert(docs)
    return s


def test_unfiltered_search_scores_descending(store: QdrantStore) -> None:
    hits = store.search("vector search", k=4)
    assert len(hits) == 4
    scores = [h["score"] for h in hits]
    assert scores == sorted(scores, reverse=True)


def test_payload_filter_applies(store: QdrantStore) -> None:
    hits = store.search("vector search", k=5, lang="de")
    assert [h["id"] for h in hits] == [100]


def test_filter_is_applied_before_top_k(store: QdrantStore) -> None:
    hits = store.search("vector search", k=3, min_year=2021)
    assert len(hits) == 3
    assert all(h["year"] >= 2021 for h in hits)


def test_upsert_same_id_replaces(store: QdrantStore) -> None:
    store.upsert([Doc(1, "replaced text", "fr", 2000)])
    hits = store.search("replaced text", k=1, lang="fr")
    assert hits[0]["text"] == "replaced text"
