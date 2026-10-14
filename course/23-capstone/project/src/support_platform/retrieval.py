"""Hybrid retrieval: dense + BM25 with reciprocal rank fusion, reranking and evaluation."""

from __future__ import annotations

import hashlib
import re
import uuid
from dataclasses import dataclass, field
from typing import Any, Protocol

import numpy as np
from rank_bm25 import BM25Okapi

from support_platform.ingest import ChunkRecord

STOPWORDS = {
    "a",
    "an",
    "the",
    "is",
    "are",
    "was",
    "were",
    "be",
    "to",
    "of",
    "and",
    "or",
    "in",
    "on",
    "for",
    "with",
    "my",
    "i",
    "me",
    "you",
    "your",
    "we",
    "our",
    "it",
    "do",
    "does",
    "did",
    "how",
    "what",
    "when",
    "where",
    "can",
    "will",
    "this",
    "that",
    "from",
    "at",
    "by",
    "if",
    "after",
    "until",
    "get",
    "keep",
    "keeps",
    "much",
    "long",
}
SYNONYMS = {
    "money": "refund",
    "reimbursement": "refund",
    "refunds": "refund",
    "billed": "charged",
    "twice": "duplicate",
    "parcel": "track",
    "package": "track",
    "where": "track",
    "arrive": "delivery",
    "shipping": "delivery",
    "crashing": "crash",
    "crashes": "crash",
    "price": "costs",
    "cost": "costs",
    "subscription": "subscription",
    "cancel": "cancelling",
    "login": "password",
    "forgot": "password",
}


def tokens(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower()) if w not in STOPWORDS]


def normalised(text: str) -> list[str]:
    return [
        SYNONYMS.get(w, w)
        for w in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())
        if SYNONYMS.get(w, w) not in STOPWORDS
    ]


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> np.ndarray: ...


class HashingEmbedder:
    """Deterministic offline embedder: hashed normalised words, L2-normalised."""

    def __init__(self, dim: int = 512) -> None:
        self.dim = dim

    def embed(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), self.dim), dtype=np.float32)
        for i, text in enumerate(texts):
            for w in normalised(text):
                h = int(hashlib.sha1(w.encode()).hexdigest(), 16)
                out[i, h % self.dim] += 1.0 if (h >> 20) % 2 else -1.0
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        return out / np.where(norms == 0, 1, norms)


class SentenceTransformerEmbedder:
    def __init__(self, model: str = "sentence-transformers/all-MiniLM-L6-v2") -> None:
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(model)

    def embed(self, texts: list[str]) -> np.ndarray:
        return np.asarray(self.model.encode(texts, normalize_embeddings=True), dtype=np.float32)


class Reranker(Protocol):
    def score(self, query: str, texts: list[str]) -> list[float]: ...


class OverlapReranker:
    def score(self, query: str, texts: list[str]) -> list[float]:
        q = set(normalised(query))
        return [len(q & set(normalised(t))) / (len(q) or 1) for t in texts]


class CrossEncoderReranker:
    def __init__(self, model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2") -> None:
        from sentence_transformers import CrossEncoder

        self.model = CrossEncoder(model)

    def score(self, query: str, texts: list[str]) -> list[float]:
        return [float(s) for s in self.model.predict([(query, t) for t in texts])]


@dataclass
class Hit:
    record: ChunkRecord
    score: float
    relevance: float


@dataclass
class _TenantIndex:
    records: list[ChunkRecord] = field(default_factory=list)
    vectors: np.ndarray = field(default_factory=lambda: np.zeros((0, 0), dtype=np.float32))
    bm25: BM25Okapi | None = None


class ChromaStore:
    """Optional vector store backed by an in-memory Chroma collection."""

    def __init__(self) -> None:
        import chromadb
        from chromadb.config import Settings

        client = chromadb.EphemeralClient(settings=Settings(anonymized_telemetry=False))
        self.col = client.get_or_create_collection(
            f"chunks-{uuid.uuid4().hex[:8]}",
            metadata={"hnsw:space": "cosine"},
            embedding_function=None,
        )

    def upsert(self, records: list[ChunkRecord], vectors: np.ndarray) -> None:
        self.col.upsert(
            ids=[r.id for r in records],
            embeddings=vectors.tolist(),
            documents=[r.text for r in records],
            metadatas=[{"tenant": r.tenant, "source": r.source} for r in records],
        )

    def delete(self, tenant: str, source: str) -> None:
        self.col.delete(where={"$and": [{"tenant": tenant}, {"source": source}]})

    def query(self, tenant: str, vector: np.ndarray, k: int) -> list[tuple[str, float]]:
        res: Any = self.col.query(
            query_embeddings=[vector.tolist()], n_results=k, where={"tenant": tenant}
        )
        return [(i, 1 - d) for i, d in zip(res["ids"][0], res["distances"][0], strict=True)]


class HybridRetriever:
    def __init__(
        self,
        embedder: Embedder,
        reranker: Reranker | None = None,
        rrf_k: int = 60,
        candidates: int = 20,
        chroma: bool = False,
    ) -> None:
        self.embedder, self.reranker, self.rrf_k, self.candidates = (
            embedder,
            reranker,
            rrf_k,
            candidates,
        )
        self._idx: dict[str, _TenantIndex] = {}
        self._chroma = ChromaStore() if chroma else None

    # Indexer protocol -------------------------------------------------
    def upsert(self, tenant: str, records: list[ChunkRecord]) -> None:
        if not records:
            return
        ix = self._idx.setdefault(tenant, _TenantIndex())
        new_ids = {r.id for r in records}
        keep = [i for i, r in enumerate(ix.records) if r.id not in new_ids]
        vecs = self.embedder.embed([f"{r.title} {r.heading} {r.text}" for r in records])
        old = ix.vectors[keep] if len(keep) else np.zeros((0, vecs.shape[1]), dtype=np.float32)
        ix.records = [ix.records[i] for i in keep] + list(records)
        ix.vectors = np.vstack([old, vecs])
        ix.bm25 = None
        if self._chroma is not None:
            self._chroma.upsert(list(records), vecs)

    def delete_document(self, tenant: str, source: str) -> None:
        ix = self._idx.get(tenant)
        if ix is None:
            return
        keep = [i for i, r in enumerate(ix.records) if r.source != source]
        ix.records = [ix.records[i] for i in keep]
        ix.vectors = ix.vectors[keep]
        ix.bm25 = None
        if self._chroma is not None:
            self._chroma.delete(tenant, source)

    # Search ------------------------------------------------------------
    def count(self, tenant: str) -> int:
        return len(self._idx.get(tenant, _TenantIndex()).records)

    def dense(self, tenant: str, query: str, k: int) -> list[tuple[int, float]]:
        ix = self._idx.get(tenant)
        if ix is None or not ix.records:
            return []
        q = self.embedder.embed([query])[0]
        if self._chroma is not None:
            pos = {r.id: i for i, r in enumerate(ix.records)}
            return [
                (pos[i], s)
                for i, s in self._chroma.query(tenant, q, min(k, len(ix.records)))
                if i in pos
            ]
        sims = ix.vectors @ q
        order = np.argsort(-sims)[:k]
        return [(int(i), float(sims[i])) for i in order]

    def sparse(self, tenant: str, query: str, k: int) -> list[tuple[int, float]]:
        ix = self._idx.get(tenant)
        if ix is None or not ix.records:
            return []
        if ix.bm25 is None:
            ix.bm25 = BM25Okapi(
                [tokens(f"{r.title} {r.heading} {r.text}") or ["_"] for r in ix.records]
            )
        scores = ix.bm25.get_scores(tokens(query))
        order = [int(i) for i in np.argsort(-scores)[:k] if scores[i] > 0]
        return [(i, float(scores[i])) for i in order]

    def search(self, tenant: str, query: str, k: int = 5, mode: str = "hybrid") -> list[Hit]:
        ix = self._idx.get(tenant)
        if ix is None or not ix.records:
            return []
        dense = self.dense(tenant, query, len(ix.records))
        relevance = dict(dense)
        rankings = {
            "dense": [dense[: self.candidates]],
            "bm25": [self.sparse(tenant, query, self.candidates)],
            "hybrid": [dense[: self.candidates], self.sparse(tenant, query, self.candidates)],
        }[mode]
        fused: dict[int, float] = {}
        for ranking in rankings:
            for rank, (i, _) in enumerate(ranking, start=1):
                fused[i] = fused.get(i, 0.0) + 1.0 / (self.rrf_k + rank)
        order = sorted(fused, key=lambda i: -fused[i])
        if self.reranker is not None and order:
            top = order[: self.candidates]
            scores = self.reranker.score(query, [ix.records[i].text for i in top])
            order = [
                i
                for _, i in sorted(
                    zip(scores, top, strict=True), key=lambda p: (-p[0], top.index(p[1]))
                )
            ]
        return [Hit(ix.records[i], fused[i], relevance.get(i, 0.0)) for i in order[:k]]


def evaluate(
    retriever: HybridRetriever,
    tenant: str,
    golden: list[tuple[str, str]],
    k: int = 3,
    mode: str = "hybrid",
) -> dict[str, float]:
    hits, rr = 0, 0.0
    for query, source in golden:
        sources = [h.record.source for h in retriever.search(tenant, query, k=k, mode=mode)]
        if source in sources:
            hits += 1
            rr += 1 / (sources.index(source) + 1)
    return {"recall": round(hits / len(golden), 3), "mrr": round(rr / len(golden), 3)}
