"""LLM-as-judge: rubric prompts, validated outputs, position-bias control, agreement."""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Sequence
from typing import Literal, Protocol

from pydantic import BaseModel, Field

RUBRIC = """Score the answer from 1 to 5 for correctness against the reference.
5: fully correct and complete. 4: correct, minor omission. 3: partially correct.
2: mostly incorrect. 1: incorrect or off-topic.
Return JSON: {"reason": "<one sentence>", "score": <1-5>}"""


class Verdict(BaseModel):
    reason: str = Field(min_length=1)
    score: int = Field(ge=1, le=5)


def rubric_prompt(question: str, reference: str, answer: str) -> str:
    return f"{RUBRIC}\n\nQuestion: {question}\nReference: {reference}\nAnswer: {answer}"


def parse_verdict(raw: str) -> Verdict:
    start, end = raw.find("{"), raw.rfind("}")
    return Verdict.model_validate(json.loads(raw[start : end + 1]))


Choice = Literal["A", "B"]


class PairJudge(Protocol):
    def compare(self, question: str, first: str, second: str) -> Choice: ...


class SimulatedJudge:
    """Prefers the truly better answer (by a hidden quality score) unless the gap is
    below `position_bias`, in which case it picks whichever answer came first."""

    def __init__(self, quality: dict[str, float], position_bias: float) -> None:
        self.quality, self.bias = quality, position_bias

    def compare(self, question: str, first: str, second: str) -> Choice:
        gap = self.quality[first] - self.quality[second]
        if abs(gap) <= self.bias:
            return "A"
        return "A" if gap > 0 else "B"


def debiased(judge: PairJudge, question: str, x: str, y: str) -> Literal["x", "y", "tie"]:
    first = judge.compare(question, x, y)
    second = judge.compare(question, y, x)
    if first == "A" and second == "B":
        return "x"
    if first == "B" and second == "A":
        return "y"
    return "tie"


def accuracy(a: Sequence[str], b: Sequence[str]) -> float:
    return sum(x == y for x, y in zip(a, b, strict=True)) / len(a)


def cohen_kappa(a: Sequence[str], b: Sequence[str]) -> float:
    n = len(a)
    po = accuracy(a, b)
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)
