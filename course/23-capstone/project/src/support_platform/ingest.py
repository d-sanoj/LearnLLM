"""Parse, chunk and index documents idempotently."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from typing import Literal, Protocol

from sqlalchemy import select

from support_platform.db import Repository
from support_platform.domain import Chunk, Document, utcnow


@dataclass(frozen=True)
class ChunkRecord:
    id: str
    tenant: str
    source: str
    title: str
    heading: str
    text: str


class Indexer(Protocol):
    def upsert(self, tenant: str, records: list[ChunkRecord]) -> None: ...

    def delete_document(self, tenant: str, source: str) -> None: ...


@dataclass(frozen=True)
class IngestResult:
    status: Literal["created", "updated", "unchanged"]
    chunks: int
    version: int


def content_hash(text: str) -> str:
    return hashlib.sha256(text.strip().encode()).hexdigest()


def parse_markdown(text: str) -> tuple[str, list[tuple[str, str]]]:
    title_match = re.search(r"^# +(.+)$", text, flags=re.M)
    title = title_match.group(1).strip() if title_match else "Untitled"
    parts = re.split(r"^## +(.+)$", text, flags=re.M)
    sections = []
    intro = re.sub(r"^# +.+$", "", parts[0], flags=re.M).strip()
    if intro:
        sections.append(("", intro))
    for i in range(1, len(parts) - 1, 2):
        body = parts[i + 1].strip()
        if body:
            sections.append((parts[i].strip(), body))
    return title, sections


def _sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def chunk_sections(
    sections: list[tuple[str, str]], max_chars: int = 600, overlap: int = 1
) -> list[tuple[str, str]]:
    """Split long sections at paragraph, then sentence boundaries; `overlap` sentences repeat between chunks."""
    chunks: list[tuple[str, str]] = []
    for heading, body in sections:
        if len(body) <= max_chars:
            chunks.append((heading, body))
            continue
        sentences = [s for para in body.split("\n\n") for s in _sentences(para)]
        current: list[str] = []
        for s in sentences:
            if current and len(" ".join([*current, s])) > max_chars:
                chunks.append((heading, " ".join(current)))
                current = current[-overlap:] if overlap else []
            current.append(s)
        if current:
            chunks.append((heading, " ".join(current)))
    return chunks


class IngestionService:
    def __init__(self, repo: Repository, index: Indexer, max_chars: int = 600) -> None:
        self.repo, self.index, self.max_chars = repo, index, max_chars

    def ingest(self, tenant: str, source: str, text: str) -> IngestResult:
        digest = content_hash(text)
        title, sections = parse_markdown(text)
        pieces = chunk_sections(sections, self.max_chars)
        with self.repo.session() as s:
            doc = s.scalar(
                select(Document).where(Document.tenant == tenant, Document.source == source)
            )
            if doc is not None and doc.content_hash == digest:
                return IngestResult("unchanged", len(doc.chunks), doc.version)
            status: Literal["created", "updated"] = "created" if doc is None else "updated"
            if doc is None:
                doc = Document(
                    tenant=tenant, source=source, title=title, content_hash=digest, version=1
                )
                s.add(doc)
            else:
                doc.title, doc.content_hash, doc.version, doc.updated_at = (
                    title,
                    digest,
                    doc.version + 1,
                    utcnow(),
                )
                doc.chunks.clear()
            s.flush()
            records = [
                ChunkRecord(f"{tenant}:{source}:{i}", tenant, source, title, h, t)
                for i, (h, t) in enumerate(pieces)
            ]
            doc.chunks.extend(
                Chunk(id=r.id, tenant=tenant, idx=i, heading=r.heading, text=r.text)
                for i, r in enumerate(records)
            )
            version = doc.version
        self.index.delete_document(tenant, source)
        self.index.upsert(tenant, records)
        return IngestResult(status, len(records), version)

    def delete(self, tenant: str, source: str) -> bool:
        with self.repo.session() as s:
            doc = s.scalar(
                select(Document).where(Document.tenant == tenant, Document.source == source)
            )
            if doc is None:
                return False
            s.delete(doc)
        self.index.delete_document(tenant, source)
        return True

    def ingest_all(self, corpus: dict[str, dict[str, str]]) -> dict[str, int]:
        counts: dict[str, int] = {}
        for tenant, docs in corpus.items():
            for source, text in docs.items():
                status = self.ingest(tenant, source, text).status
                counts[status] = counts.get(status, 0) + 1
        return counts
