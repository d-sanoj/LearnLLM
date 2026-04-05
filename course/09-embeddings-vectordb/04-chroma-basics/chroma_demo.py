"""A small document store on top of a Chroma collection."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from typing import Any

import chromadb
import numpy as np
from chromadb.config import Settings


def hash_embed(texts: list[str], dim: int = 128) -> list[list[float]]:
    """Deterministic hashing embedder so examples and tests run offline."""
    out = np.zeros((len(texts), dim), dtype=np.float32)
    for i, text in enumerate(texts):
        for tok in re.findall(r"[a-z0-9]+", text.lower()):
            h = int.from_bytes(hashlib.blake2b(tok.encode(), digest_size=8).digest(), "little")
            out[i, h % dim] += 1.0
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)
    return out.tolist()


@dataclass
class Hit:
    id: str
    text: str
    distance: float
    metadata: dict[str, Any]


def make_client(path: str | None = None) -> Any:
    settings = Settings(anonymized_telemetry=False)
    if path is None:
        return chromadb.EphemeralClient(settings=settings)
    return chromadb.PersistentClient(path=path, settings=settings)


class DocStore:
    def __init__(self, client: Any, name: str = "docs") -> None:
        self.col = client.get_or_create_collection(
            name, metadata={"hnsw:space": "cosine"}, embedding_function=None
        )

    @staticmethod
    def make_id(source: str, chunk: int) -> str:
        return hashlib.sha1(f"{source}#{chunk}".encode()).hexdigest()[:16]

    def upsert(self, source: str, chunks: list[str], **meta: Any) -> list[str]:
        ids = [self.make_id(source, i) for i in range(len(chunks))]
        metas = [{"source": source, "chunk": i, **meta} for i in range(len(chunks))]
        self.col.upsert(ids=ids, embeddings=hash_embed(chunks), documents=chunks, metadatas=metas)
        return ids

    def search(self, query: str, k: int = 3, where: dict[str, Any] | None = None) -> list[Hit]:
        res = self.col.query(query_embeddings=hash_embed([query]), n_results=k, where=where)
        return [
            Hit(i, d, float(dist), dict(m))
            for i, d, dist, m in zip(
                res["ids"][0],
                res["documents"][0],
                res["distances"][0],
                res["metadatas"][0],
                strict=True,
            )
        ]

    def delete_source(self, source: str) -> None:
        self.col.delete(where={"source": source})

    def count(self) -> int:
        return int(self.col.count())


if __name__ == "__main__":
    store = DocStore(make_client())
    store.upsert("faq", ["Refunds take five days.", "Shipping is free over 50 euros."], lang="en")
    store.upsert("faq-de", ["Rückerstattungen dauern fünf Tage."], lang="de")
    for hit in store.search("how long do refunds take", where={"lang": "en"}):
        print(f"{hit.distance:.3f} {hit.text}")
