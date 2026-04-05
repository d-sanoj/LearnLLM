"""Vector store port and an in-memory NumPy implementation."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from typing import Protocol

import numpy as np
from numpy.typing import NDArray


class Embedder(Protocol):
    def encode(self, texts: list[str]) -> NDArray[np.float32]: ...


class HashingEmbedder:
    def __init__(self, dim: int = 256) -> None:
        self.dim = dim

    def encode(self, texts: list[str]) -> NDArray[np.float32]:
        out = np.zeros((len(texts), self.dim), dtype=np.float32)
        for i, t in enumerate(texts):
            for tok in re.findall(r"[a-z0-9]+", t.lower()):
                h = int.from_bytes(hashlib.blake2b(tok.encode(), digest_size=8).digest(), "little")
                out[i, h % self.dim] += 1.0
        return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


@dataclass
class Record:
    id: str
    text: str
    tags: list[str] = field(default_factory=list)


@dataclass
class Match:
    record: Record
    score: float


class VectorStore(Protocol):
    def upsert(self, records: list[Record]) -> None: ...
    def delete(self, record_id: str) -> bool: ...
    def search(self, query: str, k: int, tag: str | None = None) -> list[Match]: ...
    def __len__(self) -> int: ...


class InMemoryStore:
    def __init__(self, embedder: Embedder) -> None:
        self.embedder = embedder
        self.records: dict[str, Record] = {}
        self.vectors: dict[str, NDArray[np.float32]] = {}

    def upsert(self, records: list[Record]) -> None:
        vecs = self.embedder.encode([r.text for r in records])
        for r, v in zip(records, vecs, strict=True):
            self.records[r.id] = r
            self.vectors[r.id] = v

    def delete(self, record_id: str) -> bool:
        self.vectors.pop(record_id, None)
        return self.records.pop(record_id, None) is not None

    def search(self, query: str, k: int, tag: str | None = None) -> list[Match]:
        ids = [i for i, r in self.records.items() if tag is None or tag in r.tags]
        if not ids:
            return []
        q = self.embedder.encode([query])[0]
        sims = np.stack([self.vectors[i] for i in ids]) @ q
        order = np.argsort(-sims)[:k]
        return [Match(self.records[ids[j]], float(sims[j])) for j in order]

    def __len__(self) -> int:
        return len(self.records)
