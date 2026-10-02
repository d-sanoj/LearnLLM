"""Group fairness metrics and simple hallucination checks."""

from __future__ import annotations

import re
from collections import Counter

import numpy as np


def selection_rates(pred: np.ndarray, group: np.ndarray) -> dict[str, float]:
    return {str(g): float(pred[group == g].mean()) for g in np.unique(group)}


def demographic_parity_difference(pred: np.ndarray, group: np.ndarray) -> float:
    rates = selection_rates(pred, group).values()
    return round(max(rates) - min(rates), 4)


def disparate_impact(pred: np.ndarray, group: np.ndarray) -> float:
    rates = selection_rates(pred, group).values()
    return round(min(rates) / max(rates), 4)


def equal_opportunity_difference(y: np.ndarray, pred: np.ndarray, group: np.ndarray) -> float:
    tprs = [float(pred[(group == g) & (y == 1)].mean()) for g in np.unique(group)]
    return round(max(tprs) - min(tprs), 4)


def bootstrap_ci(
    y: np.ndarray, pred: np.ndarray, group: np.ndarray, n: int = 500, seed: int = 0
) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n):
        idx = rng.integers(0, len(y), len(y))
        vals.append(equal_opportunity_difference(y[idx], pred[idx], group[idx]))
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def synthetic_escalations(
    n: int = 4000, bias: float = 0.25, seed: int = 0
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Urgent tickets (y=1) written in Spanish are missed more often by a biased model."""
    rng = np.random.default_rng(seed)
    group = rng.choice(np.array(["en", "es"]), size=n, p=[0.7, 0.3])
    y = (rng.random(n) < 0.3).astype(int)
    p_detect = np.where(group == "es", 0.9 - bias, 0.9)
    pred = np.where(y == 1, rng.random(n) < p_detect, rng.random(n) < 0.05).astype(int)
    return y, pred, group


def _claims(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


STOP = {
    "the",
    "a",
    "an",
    "is",
    "are",
    "to",
    "of",
    "and",
    "in",
    "for",
    "on",
    "you",
    "your",
    "we",
    "our",
    "can",
    "be",
    "within",
    "will",
    "also",
    "by",
}


def _content_words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


def ungrounded_claims(answer: str, sources: list[str], threshold: float = 0.6) -> list[str]:
    src: set[str] = set().union(*(_content_words(s) for s in sources))
    out = []
    for c in _claims(answer):
        words = _content_words(c)
        if words and len(words & src) / len(words) < threshold:
            out.append(c)
    return out


def inconsistent_numbers(samples: list[str]) -> set[str]:
    """Numbers that appear in some samples but not a majority: likely hallucinated details."""
    counts = Counter(n for s in samples for n in set(re.findall(r"\d+(?:\.\d+)?", s)))
    return {n for n, c in counts.items() if c <= len(samples) / 2}
