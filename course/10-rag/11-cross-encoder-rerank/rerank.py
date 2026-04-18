"""Two-stage retrieval: cheap first stage, cross-encoder rerank."""

from __future__ import annotations

import re
from typing import Protocol

MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"


class Reranker(Protocol):
    def score(self, query: str, docs: list[str]) -> list[float]: ...


def _words(t: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", t.lower())


class KeywordReranker:
    """Offline stand-in: term overlap plus a bonus for the query's bigrams in order."""

    def score(self, query: str, docs: list[str]) -> list[float]:
        q = _words(query)
        bigrams = {" ".join(p) for p in zip(q, q[1:], strict=False)}
        out = []
        for d in docs:
            words = _words(d)
            text = " ".join(words)
            overlap = len(set(q) & set(words)) / max(len(set(q)), 1)
            out.append(overlap + sum(2.0 for b in bigrams if b in text))
        return out


class CrossEncoderReranker:
    def __init__(self, model_name: str = MODEL) -> None:
        from sentence_transformers import CrossEncoder

        self.model = CrossEncoder(model_name, device="cpu")

    def score(self, query: str, docs: list[str]) -> list[float]:
        return [float(s) for s in self.model.predict([(query, d) for d in docs])]


def first_stage(query: str, docs: list[str]) -> list[int]:
    """Cheap recall: count shared words (no order, no phrases)."""
    q = set(_words(query))
    return sorted(range(len(docs)), key=lambda i: (-len(q & set(_words(docs[i]))), i))


def two_stage(
    query: str, docs: list[str], reranker: Reranker, top_n: int = 10, k: int = 3
) -> list[int]:
    candidates = first_stage(query, docs)[:top_n]
    scores = reranker.score(query, [docs[i] for i in candidates])
    order = sorted(range(len(candidates)), key=lambda j: -scores[j])
    return [candidates[j] for j in order][:k]
