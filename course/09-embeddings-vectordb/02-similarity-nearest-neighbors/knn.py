"""Similarity metrics and exact top-k search with NumPy."""

from __future__ import annotations

from typing import Literal

import numpy as np
from numpy.typing import NDArray

Metric = Literal["dot", "cosine", "l2"]
F32 = NDArray[np.float32]
I64 = NDArray[np.int64]


def normalize(x: F32) -> F32:
    return (x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)).astype(np.float32)


def scores(queries: F32, corpus: F32, metric: Metric) -> F32:
    """Higher is better for every metric (L2 is returned negated)."""
    if metric == "dot":
        return (queries @ corpus.T).astype(np.float32)
    if metric == "cosine":
        return (normalize(queries) @ normalize(corpus).T).astype(np.float32)
    sq = (queries**2).sum(1)[:, None] - 2 * queries @ corpus.T + (corpus**2).sum(1)[None, :]
    return (-np.sqrt(np.maximum(sq, 0.0))).astype(np.float32)


def top_k(queries: F32, corpus: F32, k: int, metric: Metric = "cosine") -> tuple[I64, F32]:
    """Return (indices, scores) of shape (n_queries, k), best first."""
    s = scores(np.atleast_2d(queries), corpus, metric)
    k = min(k, corpus.shape[0])
    part = np.argpartition(-s, k - 1, axis=1)[:, :k]
    part_scores = np.take_along_axis(s, part, axis=1)
    order = np.argsort(-part_scores, axis=1)
    idx = np.take_along_axis(part, order, axis=1).astype(np.int64)
    return idx, np.take_along_axis(s, idx, axis=1)


def recall_at_k(found: I64, truth: I64) -> float:
    hits = sum(len(set(f.tolist()) & set(t.tolist())) for f, t in zip(found, truth, strict=True))
    return hits / truth.size


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    corpus = rng.normal(size=(10_000, 64)).astype(np.float32)
    idx, sc = top_k(corpus[:2], corpus, k=3)
    print(idx, sc.round(3))
