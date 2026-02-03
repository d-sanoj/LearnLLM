from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Classification:
    category: str
    confidence: float


class Classifier(Protocol):
    def classify(self, text: str) -> Classification: ...
