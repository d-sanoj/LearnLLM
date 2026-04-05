"""A tiny retrieval benchmark harness for comparing embedding models."""

from __future__ import annotations

import hashlib
import math
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

Encoder = Callable[[list[str]], NDArray[np.float32]]


def hashing_encoder(dim: int) -> Encoder:
    def encode(texts: list[str]) -> NDArray[np.float32]:
        out = np.zeros((len(texts), dim), dtype=np.float32)
        for i, t in enumerate(texts):
            for tok in re.findall(r"[a-z0-9]+", t.lower()):
                h = int.from_bytes(hashlib.blake2b(tok.encode(), digest_size=8).digest(), "little")
                out[i, h % dim] += 1.0
        return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)

    return encode


@dataclass
class EvalSet:
    corpus: dict[str, str]
    queries: dict[str, str]
    relevant: dict[str, set[str]]


@dataclass
class Scores:
    recall_at_k: float
    mrr: float
    ndcg_at_k: float


def recall(ranked: Sequence[str], rel: set[str], k: int) -> float:
    return len(set(ranked[:k]) & rel) / len(rel)


def reciprocal_rank(ranked: Sequence[str], rel: set[str]) -> float:
    return next((1.0 / (i + 1) for i, d in enumerate(ranked) if d in rel), 0.0)


def ndcg(ranked: Sequence[str], rel: set[str], k: int) -> float:
    dcg = sum(1.0 / math.log2(i + 2) for i, d in enumerate(ranked[:k]) if d in rel)
    ideal = sum(1.0 / math.log2(i + 2) for i in range(min(len(rel), k)))
    return dcg / ideal


def evaluate(encoder: Encoder, data: EvalSet, k: int = 3) -> Scores:
    ids = list(data.corpus)
    doc_vecs = encoder([data.corpus[i] for i in ids])
    qids = list(data.queries)
    q_vecs = encoder([data.queries[q] for q in qids])
    sims = q_vecs @ doc_vecs.T
    r = m = n = 0.0
    for row, q in enumerate(qids):
        ranked = [ids[j] for j in np.argsort(-sims[row])]
        rel = data.relevant[q]
        r += recall(ranked, rel, k)
        m += reciprocal_rank(ranked, rel)
        n += ndcg(ranked, rel, k)
    total = len(qids)
    return Scores(r / total, m / total, n / total)


def storage_mb(n_vectors: int, dim: int, bytes_per_value: int = 4) -> float:
    return n_vectors * dim * bytes_per_value / 1_000_000


SAMPLE = EvalSet(
    corpus={
        "d1": "how to reset your password from the login page",
        "d2": "refund policy for cancelled orders",
        "d3": "shipping times for international parcels",
        "d4": "changing the email address on your account",
        "d5": "password requirements and security rules",
        "d6": "tracking a parcel after dispatch",
    },
    queries={
        "q1": "forgot password reset",
        "q2": "when will my parcel arrive international shipping",
        "q3": "refund for cancelled order",
        "q4": "update account email address",
    },
    relevant={"q1": {"d1", "d5"}, "q2": {"d3", "d6"}, "q3": {"d2"}, "q4": {"d4"}},
)

if __name__ == "__main__":
    for dim in (4, 16, 256):
        print(
            dim, evaluate(hashing_encoder(dim), SAMPLE), f"{storage_mb(1_000_000, dim):.0f} MB/1M"
        )
