"""Faithfulness and answer relevance with a pluggable judge."""

from __future__ import annotations

import re
from typing import Protocol

STOP = {
    "the",
    "a",
    "an",
    "is",
    "are",
    "of",
    "to",
    "in",
    "and",
    "for",
    "on",
    "be",
    "it",
    "do",
    "does",
    "how",
    "what",
    "many",
    "much",
    "i",
    "you",
    "your",
    "with",
    "by",
    "per",
}


def content_words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


def split_claims(answer: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", re.sub(r"\[\d+\]", "", answer).strip())
    return [p.strip() for p in parts if p.strip()]


class Judge(Protocol):
    def supported(self, claim: str, context: str) -> bool: ...


class OverlapJudge:
    """Deterministic judge: a claim is supported if most of its content words appear in context."""

    def __init__(self, threshold: float = 0.8) -> None:
        self.threshold = threshold

    def supported(self, claim: str, context: str) -> bool:
        words = content_words(claim)
        return not words or len(words & content_words(context)) / len(words) >= self.threshold


def faithfulness(answer: str, context: str, judge: Judge) -> float:
    claims = split_claims(answer)
    if not claims:
        return 1.0
    return sum(judge.supported(c, context) for c in claims) / len(claims)


def answer_relevance(question: str, answer: str) -> float:
    q = content_words(question)
    return len(q & content_words(answer)) / len(q) if q else 0.0


def judge_agreement(judge: Judge, labelled: list[tuple[str, str, bool]]) -> float:
    return sum(judge.supported(c, ctx) == label for c, ctx, label in labelled) / len(labelled)
