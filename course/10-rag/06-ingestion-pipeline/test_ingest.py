from pathlib import Path

import pytest

from ingest import DictStore, Ingestor, length_embed, paragraph_chunker


@pytest.fixture
def env(tmp_path: Path) -> tuple[Path, DictStore, Ingestor]:
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "a.md").write_text("A one\n\nA two\n\nA three")
    (docs / "b.md").write_text("B one")
    store = DictStore()
    return docs, store, Ingestor(store, tmp_path / "manifest.json", paragraph_chunker, length_embed)


def texts(store: DictStore) -> set[str]:
    return {v["text"] for v in store.items.values()}


def test_first_run_adds_and_second_is_noop(env: tuple[Path, DictStore, Ingestor]) -> None:
    docs, store, ing = env
    r1 = ing.run(docs)
    assert r1.added == ["a.md", "b.md"]
    assert len(store.items) == 4
    calls = store.upsert_calls
    r2 = ing.run(docs)
    assert r2.unchanged == ["a.md", "b.md"]
    assert store.upsert_calls == calls


def test_shrinking_document_removes_stale_chunks(env: tuple[Path, DictStore, Ingestor]) -> None:
    docs, store, ing = env
    ing.run(docs)
    (docs / "a.md").write_text("A one, edited")
    r = ing.run(docs)
    assert r.updated == ["a.md"]
    assert texts(store) == {"A one, edited", "B one"}


def test_deleted_file_is_removed(env: tuple[Path, DictStore, Ingestor]) -> None:
    docs, store, ing = env
    ing.run(docs)
    (docs / "b.md").unlink()
    r = ing.run(docs)
    assert r.deleted == ["b.md"]
    assert texts(store) == {"A one", "A two", "A three"}
    assert ing.run(docs).deleted == []
