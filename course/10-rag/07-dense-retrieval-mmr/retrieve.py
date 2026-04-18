"""Dense retrieval with score thresholds and maximal marginal relevance."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

F32 = NDArray[np.float32]


def embed(texts: list[str], dim: int = 256) -> F32:
    out = np.zeros((len(texts), dim), dtype=np.float32)
    for i, t in enumerate(texts):
        for tok in re.findall(r"[a-z0-9]+", t.lower()):
            out[i, int(hashlib.sha1(tok.encode()).hexdigest(), 16) % dim] += 1.0
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


def mmr(query: F32, docs: F32, k: int, lam: float = 0.5) -> list[int]:
    relevance = docs @ query
    selected: list[int] = []
    candidates = list(range(len(docs)))
    while candidates and len(selected) < k:
        if selected:
            redundancy = (docs[candidates] @ docs[selected].T).max(axis=1)
        else:
            redundancy = np.zeros(len(candidates))
        score = lam * relevance[candidates] - (1 - lam) * redundancy
        best = candidates[int(np.argmax(score))]
        selected.append(best)
        candidates.remove(best)
    return selected


@dataclass
class Hit:
    index: int
    text: str
    score: float


class DenseRetriever:
    def __init__(self, texts: list[str]) -> None:
        self.texts = texts
        self.vectors = embed(texts)

    def search(
        self, query: str, k: int = 3, min_score: float = 0.0, lam: float | None = None
    ) -> list[Hit]:
        q = embed([query])[0]
        scores = self.vectors @ q
        order = mmr(q, self.vectors, k, lam) if lam is not None else list(np.argsort(-scores)[:k])
        return [
            Hit(int(i), self.texts[i], float(scores[i])) for i in order if scores[i] >= min_score
        ]
