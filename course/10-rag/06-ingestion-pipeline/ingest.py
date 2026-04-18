"""Idempotent, incremental ingestion with content hashes and stale-chunk deletion."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol


class Store(Protocol):
    def upsert(self, items: dict[str, dict[str, Any]]) -> None: ...
    def delete(self, ids: list[str]) -> None: ...


class DictStore:
    def __init__(self) -> None:
        self.items: dict[str, dict[str, Any]] = {}
        self.upsert_calls = 0

    def upsert(self, items: dict[str, dict[str, Any]]) -> None:
        self.upsert_calls += 1
        self.items.update(items)

    def delete(self, ids: list[str]) -> None:
        for i in ids:
            self.items.pop(i, None)


@dataclass
class IngestReport:
    added: list[str] = field(default_factory=list)
    updated: list[str] = field(default_factory=list)
    unchanged: list[str] = field(default_factory=list)
    deleted: list[str] = field(default_factory=list)


def chunk_id(source: str, i: int) -> str:
    return hashlib.sha256(f"{source}:{i}".encode()).hexdigest()[:20]


class Ingestor:
    def __init__(
        self,
        store: Store,
        manifest_path: Path,
        chunker: Callable[[str], list[str]],
        embed: Callable[[list[str]], list[list[float]]],
    ) -> None:
        self.store, self.manifest_path, self.chunker, self.embed = (
            store,
            manifest_path,
            chunker,
            embed,
        )

    def _load(self) -> dict[str, dict[str, Any]]:
        if self.manifest_path.exists():
            data: dict[str, dict[str, Any]] = json.loads(self.manifest_path.read_text())
            return data
        return {}

    def run(self, folder: Path) -> IngestReport:
        manifest = self._load()
        report = IngestReport()
        seen = set()
        for path in sorted(folder.rglob("*.md")):
            source = path.relative_to(folder).as_posix()
            seen.add(source)
            text = path.read_text(encoding="utf-8")
            digest = hashlib.sha256(text.encode()).hexdigest()
            old = manifest.get(source)
            if old and old["hash"] == digest:
                report.unchanged.append(source)
                continue
            chunks = self.chunker(text)
            ids = [chunk_id(source, i) for i in range(len(chunks))]
            vectors = self.embed(chunks)
            self.store.upsert(
                {
                    cid: {"text": c, "vector": v, "source": source, "chunk": i}
                    for i, (cid, c, v) in enumerate(zip(ids, chunks, vectors, strict=True))
                }
            )
            if old:
                stale = [cid for cid in old["ids"] if cid not in ids]
                self.store.delete(stale)
                report.updated.append(source)
            else:
                report.added.append(source)
            manifest[source] = {"hash": digest, "ids": ids}
        for source in sorted(set(manifest) - seen):
            self.store.delete(manifest.pop(source)["ids"])
            report.deleted.append(source)
        self.manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True))
        return report


def paragraph_chunker(text: str) -> list[str]:
    return [p.strip() for p in text.split("\n\n") if p.strip()]


def length_embed(texts: list[str]) -> list[list[float]]:
    return [[float(len(t)), float(t.count(" "))] for t in texts]
