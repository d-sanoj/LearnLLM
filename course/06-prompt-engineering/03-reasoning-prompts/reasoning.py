"""Chain-of-thought prompts, answer extraction and self-consistency voting."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

ANSWER_RE = re.compile(r"\bAnswer:\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE)


def cot_prompt(question: str) -> str:
    return (
        "Solve the problem. Think step by step, then finish with a final line\n"
        "in exactly this form: Answer: <answer>\n\n"
        f"Problem: {question}\n"
    )


def extract_answer(completion: str) -> str | None:
    matches = ANSWER_RE.findall(completion)
    return matches[-1].strip().rstrip(".").lower() if matches else None


@dataclass(frozen=True)
class Vote:
    answer: str | None
    agreement: float
    valid_samples: int


def self_consistency(completions: list[str]) -> Vote:
    answers = [a for a in (extract_answer(c) for c in completions) if a is not None]
    if not answers:
        return Vote(None, 0.0, 0)
    counts = Counter(answers)
    best_count = max(counts.values())
    # Ties are broken by first appearance, which keeps the result deterministic.
    winner = next(a for a in answers if counts[a] == best_count)
    return Vote(winner, best_count / len(answers), len(answers))
