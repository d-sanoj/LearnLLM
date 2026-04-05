"""Qdrant in local mode: collections, payloads and filtered vector search."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from typing import Any

import numpy as np
from qdrant_client import QdrantClient
from qdrant_client import models as qm

DIM = 128


def hash_embed(text: str, dim: int = DIM) -> list[float]:
    v = np.zeros(dim, dtype=np.float32)
    for tok in re.findall(r"[a-z0-9]+", text.lower()):
        h = int.from_bytes(hashlib.blake2b(tok.encode(), digest_size=8).digest(), "little")
        v[h % dim] += 1.0
    n = float(np.linalg.norm(v))
    return (v / n if n else v).tolist()


@dataclass
class Doc:
    id: int
    text: str
    lang: str
    year: int


class QdrantStore:
    def __init__(self, client: QdrantClient | None = None, name: str = "docs") -> None:
        self.client = client or QdrantClient(":memory:")
        self.name = name
        self.client.create_collection(
            name, vectors_config=qm.VectorParams(size=DIM, distance=qm.Distance.COSINE)
        )

    def upsert(self, docs: list[Doc]) -> None:
        points = [
            qm.PointStruct(
                id=d.id,
                vector=hash_embed(d.text),
                payload={"text": d.text, "lang": d.lang, "year": d.year},
            )
            for d in docs
        ]
        self.client.upsert(self.name, points=points)

    def search(
        self, query: str, k: int = 3, lang: str | None = None, min_year: int | None = None
    ) -> list[dict[str, Any]]:
        must: list[qm.Condition] = []
        if lang is not None:
            must.append(qm.FieldCondition(key="lang", match=qm.MatchValue(value=lang)))
        if min_year is not None:
            must.append(qm.FieldCondition(key="year", range=qm.Range(gte=min_year)))
        res = self.client.query_points(
            self.name,
            query=hash_embed(query),
            query_filter=qm.Filter(must=must) if must else None,
            limit=k,
            with_payload=True,
        )
        return [{"id": p.id, "score": p.score, **(p.payload or {})} for p in res.points]


if __name__ == "__main__":
    store = QdrantStore()
    store.upsert(
        [
            Doc(1, "vector search with filters", "en", 2023),
            Doc(2, "vektorsuche mit filtern", "de", 2024),
            Doc(3, "an old note on vector search", "en", 2019),
        ]
    )
    print(store.search("vector search", lang="en", min_year=2020))
