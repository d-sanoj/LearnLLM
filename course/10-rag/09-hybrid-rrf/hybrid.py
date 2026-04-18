"""Hybrid retrieval: dense + BM25 fused with Reciprocal Rank Fusion."""

from __future__ import annotations

import re
from collections import defaultdict

import numpy as np
from rank_bm25 import BM25Okapi

CONCEPTS = {
    "leave": "leave",
    "vacation": "leave",
    "holiday": "leave",
    "pto": "leave",
    "off": "leave",
    "laptop": "computer",
    "computer": "computer",
    "notebook": "computer",
    "printer": "printer",
    "print": "printer",
    "salary": "pay",
    "pay": "pay",
    "wage": "pay",
    "payroll": "pay",
    "error": "error",
    "fault": "error",
    "broken": "error",
}

DOCS = [
    "Annual leave: employees get 25 vacation days per year.",
    "Every new starter receives a laptop on day one.",
    "Printer error E1047 means the paper tray is empty.",
    "Printer error E2210 means the toner is low.",
    "Payroll runs on the 25th of each month.",
]

GOLDEN = [
    ("how much holiday time off each month", 0),
    ("which day of the month is salary paid", 4),
    ("which computer will I be given", 1),
    ("what does E2210 mean", 3),
    ("fix E1047", 2),
]


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def dense_embed(texts: list[str]) -> np.ndarray:
    names = sorted(set(CONCEPTS.values()))
    out = np.full((len(texts), len(names)), 0.01)
    for i, t in enumerate(texts):
        for tok in tokenize(t):
            if tok in CONCEPTS:
                out[i, names.index(CONCEPTS[tok])] += 1
    return out / np.linalg.norm(out, axis=1, keepdims=True)


def dense_rank(query: str, docs: list[str]) -> list[int]:
    sims = dense_embed(docs) @ dense_embed([query])[0]
    return [int(i) for i in np.argsort(-sims, kind="stable")]


def bm25_rank(query: str, docs: list[str]) -> list[int]:
    scores = BM25Okapi([tokenize(d) for d in docs]).get_scores(tokenize(query))
    return [int(i) for i in np.argsort(-scores, kind="stable")]


def rrf(rankings: list[list[int]], k: int = 60) -> list[int]:
    scores: dict[int, float] = defaultdict(float)
    for ranking in rankings:
        for rank, doc in enumerate(ranking, start=1):
            scores[doc] += 1 / (k + rank)
    return sorted(scores, key=lambda d: (-scores[d], d))


def hybrid_rank(query: str, docs: list[str]) -> list[int]:
    return rrf([dense_rank(query, docs), bm25_rank(query, docs)])


def recall_at_1(ranker: str) -> float:
    fn = {"dense": dense_rank, "bm25": bm25_rank, "hybrid": hybrid_rank}[ranker]
    return sum(fn(q, DOCS)[0] == gold for q, gold in GOLDEN) / len(GOLDEN)


if __name__ == "__main__":
    for name in ("dense", "bm25", "hybrid"):
        print(name, recall_at_1(name))
