from pathlib import Path

import pytest

from chroma_demo import DocStore, make_client


@pytest.fixture
def store() -> DocStore:
    s = DocStore(make_client(), name=f"t{id(object())}")
    s.upsert("faq", ["refunds take five days", "shipping is free over fifty"], lang="en")
    s.upsert("blog", ["our refunds policy changed", "new office opened"], lang="en", year=2024)
    s.upsert("faq-de", ["refunds dauern fünf tage"], lang="de")
    return s


def test_search_ranks_relevant_first(store: DocStore) -> None:
    hits = store.search("how long do refunds take", k=2)
    assert hits[0].text == "refunds take five days"
    assert hits[0].distance <= hits[1].distance


def test_metadata_filter(store: DocStore) -> None:
    hits = store.search("refunds", k=5, where={"lang": "de"})
    assert [h.metadata["source"] for h in hits] == ["faq-de"]
    hits = store.search("refunds", k=5, where={"$and": [{"lang": "en"}, {"year": 2024}]})
    assert {h.metadata["source"] for h in hits} == {"blog"}


def test_upsert_overwrites_and_delete(store: DocStore) -> None:
    before = store.count()
    store.upsert("faq", ["refunds take ten days", "shipping is free over fifty"], lang="en")
    assert store.count() == before
    assert store.search("refunds take", k=1, where={"source": "faq"})[0].text.endswith("ten days")
    store.delete_source("faq")
    assert store.count() == before - 2


def test_persistence(tmp_path: Path) -> None:
    DocStore(make_client(str(tmp_path))).upsert("a", ["persist me please"])
    reopened = DocStore(make_client(str(tmp_path)))
    assert reopened.count() == 1
    assert reopened.search("persist")[0].text == "persist me please"
