"""Retrieval metrics and an evaluation harness over a golden set."""

from __future__ import annotations

import json
import math
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

CORPUS = {
    "leave-1": "Full-time employees receive 25 days of paid annual leave each year.",
    "leave-2": "Up to five unused leave days may be carried over to the next year.",
    "sick-1": "A doctor's note is required after three consecutive sick days.",
    "travel-1": "Economy class is required for flights under six hours.",
    "travel-2": "The daily meal allowance on business trips is 60 euros.",
    "claims-1": "Submit expense claims within 30 days.",
    "claims-2": "Late expense claims need approval from finance; submit receipts with every claim.",
}

Retriever = Callable[[str, int], list[str]]


GOLDEN_PATH = Path(__file__).with_name("golden_qa.jsonl")


def load_golden(path: Path = GOLDEN_PATH) -> list[dict[str, object]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def recall_at_k(ranked: list[str], relevant: set[str], k: int) -> float:
    return len(set(ranked[:k]) & relevant) / len(relevant)


def precision_at_k(ranked: list[str], relevant: set[str], k: int) -> float:
    return len(set(ranked[:k]) & relevant) / k


def hit(ranked: list[str], relevant: set[str], k: int) -> float:
    return 1.0 if set(ranked[:k]) & relevant else 0.0


def mrr(ranked: list[str], relevant: set[str]) -> float:
    return next((1 / (i + 1) for i, d in enumerate(ranked) if d in relevant), 0.0)


def ndcg_at_k(ranked: list[str], relevant: set[str], k: int) -> float:
    dcg = sum(1 / math.log2(i + 2) for i, d in enumerate(ranked[:k]) if d in relevant)
    idcg = sum(1 / math.log2(i + 2) for i in range(min(k, len(relevant))))
    return dcg / idcg


@dataclass
class Report:
    recall: float
    precision: float
    hit_rate: float
    mrr: float
    ndcg: float


def evaluate(retriever: Retriever, golden: list[dict[str, object]], k: int = 3) -> Report:
    totals = [0.0] * 5
    for row in golden:
        rel = set(row["relevant"])  # type: ignore[call-overload]
        ranked = retriever(str(row["question"]), 10)
        for i, v in enumerate(
            (
                recall_at_k(ranked, rel, k),
                precision_at_k(ranked, rel, k),
                hit(ranked, rel, k),
                mrr(ranked, rel),
                ndcg_at_k(ranked, rel, k),
            )
        ):
            totals[i] += v
    n = len(golden)
    return Report(*(t / n for t in totals))


def compare(
    a: Retriever, b: Retriever, golden: list[dict[str, object]], k: int = 3
) -> dict[str, float]:
    ra, rb = evaluate(a, golden, k), evaluate(b, golden, k)
    return {
        f: getattr(rb, f) - getattr(ra, f)
        for f in ("recall", "precision", "hit_rate", "mrr", "ndcg")
    }


def _words(t: str) -> set[str]:
    stop = {"the", "a", "of", "to", "is", "do", "how", "i", "an", "be", "on", "for", "what", "can"}
    return {w for w in re.findall(r"[a-z0-9']+", t.lower()) if w not in stop}


def overlap_retriever(question: str, k: int) -> list[str]:
    q = _words(question)
    return sorted(CORPUS, key=lambda d: (-len(q & _words(CORPUS[d])), d))[:k]


def alphabetical_retriever(question: str, k: int) -> list[str]:
    return sorted(CORPUS)[:k]


if __name__ == "__main__":
    print(evaluate(overlap_retriever, load_golden()))
