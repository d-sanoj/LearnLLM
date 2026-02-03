from __future__ import annotations

from dataclasses import dataclass

from .ports import Classifier

CONFIDENCE_FLOOR = 0.6


@dataclass(frozen=True)
class TriageResult:
    category: str
    needs_human: bool


def triage(text: str, classifier: Classifier) -> TriageResult:
    if not text.strip():
        raise ValueError("ticket text is empty")
    result = classifier.classify(text)
    if result.confidence < CONFIDENCE_FLOOR:
        return TriageResult("unclassified", needs_human=True)
    return TriageResult(result.category, needs_human=False)
