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
