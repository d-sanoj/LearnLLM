"""RICE, weighted scoring and OKR progress."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

IMPACT_SCALE = {0.25, 0.5, 1, 2, 3}


@dataclass(frozen=True)
class Feature:
    name: str
    reach: int
    impact: float
    confidence: float
    effort: float

    @property
    def rice(self) -> float:
        if self.impact not in IMPACT_SCALE or not 0 < self.confidence <= 1 or self.effort <= 0:
            raise ValueError(f"{self.name}: invalid RICE inputs")
        return round(self.reach * self.impact * self.confidence / self.effort, 1)


def weighted(
    scores: dict[str, dict[str, float]], weights: dict[str, float]
) -> list[tuple[str, float]]:
    if not math.isclose(sum(weights.values()), 1.0):
        raise ValueError("weights must sum to 1")
    out = []
    for item, s in scores.items():
        if set(s) != set(weights):
            raise ValueError(f"{item}: score every criterion")
        out.append((item, round(sum(weights[c] * s[c] for c in weights), 2)))
    return sorted(out, key=lambda x: -x[1])


@dataclass(frozen=True)
class KeyResult:
    text: str
    start: float
    target: float
    current: float

    @property
    def progress(self) -> float:
        span = self.target - self.start
        if span == 0:
            return 1.0
        return round(
            min(1.0, max(0.0, (self.current - self.start) / span)), 2
        )  # works for decreasing targets


def okr_score(krs: list[KeyResult]) -> float:
    return round(sum(k.progress for k in krs) / len(krs), 2)


def looks_like_task(text: str) -> bool:
    """A key result should contain a measurable number."""
    return not re.search(r"\d", text)


CANDIDATES = [
    Feature("streaming answers", reach=800, impact=1, confidence=0.8, effort=1),
    Feature("evaluation gate", reach=1200, impact=2, confidence=0.9, effort=2),
    Feature("admin page", reach=50, impact=0.5, confidence=1.0, effort=1),
    Feature("fine-tuned classifier", reach=1200, impact=1, confidence=0.5, effort=4),
]
