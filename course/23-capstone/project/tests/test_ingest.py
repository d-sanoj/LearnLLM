import pytest
from sqlalchemy import func, select

from support_platform.db import Repository, create_schema, make_engine
from support_platform.domain import Chunk
from support_platform.ingest import ChunkRecord, IngestionService, chunk_sections, parse_markdown
from support_platform.sample_data import HELP_CENTRE


class RecordingIndex:
    def __init__(self) -> None:
        self.records: dict[str, ChunkRecord] = {}
        self.upserts = 0

    def upsert(self, tenant: str, records: list[ChunkRecord]) -> None:
        self.upserts += 1
        self.records.update({r.id: r for r in records})

    def delete_document(self, tenant: str, source: str) -> None:
        self.records = {
            k: r for k, r in self.records.items() if not (r.tenant == tenant and r.source == source)
        }


@pytest.fixture
def service() -> tuple[IngestionService, RecordingIndex, Repository]:
    engine = make_engine("sqlite+pysqlite:///:memory:")
    create_schema(engine)
    repo, index = Repository(engine), RecordingIndex()
    return IngestionService(repo, index, max_chars=200), index, repo


def test_parse_and_chunk() -> None:
    title, sections = parse_markdown(HELP_CENTRE["acme"]["help/refunds.md"])
    assert title == "Refunds" and [h for h, _ in sections] == ["Refund timing", "Duplicate charges"]
    long = " ".join(f"Sentence number {i} is here." for i in range(30))
    chunks = chunk_sections([("Long", long)], max_chars=120)
    assert len(chunks) > 3 and all(len(t) <= 120 for _, t in chunks)
    assert all(t.endswith(".") for _, t in chunks)  # never cut mid-sentence
    assert chunks[0][1].split(". ")[-1] in chunks[1][1]  # one sentence of overlap


def test_idempotent_ingestion(service: tuple[IngestionService, RecordingIndex, Repository]) -> None:
    svc, index, repo = service
    doc = HELP_CENTRE["acme"]["help/refunds.md"]
    first = svc.ingest("acme", "help/refunds.md", doc)
    again = svc.ingest("acme", "help/refunds.md", doc)
    assert (first.status, again.status) == ("created", "unchanged")
    assert index.upserts == 1
    changed = svc.ingest(
        "acme", "help/refunds.md", doc.replace("5 business days", "7 business days")
    )
    assert (changed.status, changed.version) == ("updated", 2)
    assert any("7 business days" in r.text for r in index.records.values())
    assert not any("5 business days" in r.text for r in index.records.values())
    with repo.session() as s:
        assert s.scalar(select(func.count()).select_from(Chunk)) == changed.chunks


def test_delete_and_tenants(service: tuple[IngestionService, RecordingIndex, Repository]) -> None:
    svc, index, repo = service
    counts = svc.ingest_all(HELP_CENTRE)
    assert counts == {"created": 7}
    assert svc.ingest_all(HELP_CENTRE) == {"unchanged": 7}
    assert {r.tenant for r in index.records.values()} == {"acme", "globex"}
    assert svc.delete("acme", "help/refunds.md")
    assert not svc.delete("acme", "help/refunds.md")
    assert not any(
        r.source == "help/refunds.md" and r.tenant == "acme" for r in index.records.values()
    )
    assert any(
        r.source == "help/refunds.md" and r.tenant == "globex" for r in index.records.values()
    )
