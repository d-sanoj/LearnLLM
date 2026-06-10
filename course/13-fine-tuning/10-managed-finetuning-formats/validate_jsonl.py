"""Offline validation and cost estimation for chat-format fine-tuning files."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

ROLES = {"system", "user", "assistant"}


def approx_tokens(text: str) -> int:
    return max(1, round(len(text) / 4))


@dataclass
class Report:
    examples: int = 0
    tokens: int = 0
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def validate(
    path: Path,
    max_tokens: int = 4096,
    min_examples: int = 10,
    count: Callable[[str], int] = approx_tokens,
) -> Report:
    report = Report()
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            report.errors.append(f"line {n}: invalid JSON")
            continue
        msgs = row.get("messages") if isinstance(row, dict) else None
        if not isinstance(msgs, list) or not msgs:
            report.errors.append(f"line {n}: missing 'messages' list")
            continue
        bad_role = [m.get("role") for m in msgs if m.get("role") not in ROLES]
        if bad_role:
            report.errors.append(f"line {n}: unknown role {bad_role[0]!r}")
        if not any(m.get("role") == "assistant" for m in msgs):
            report.errors.append(f"line {n}: no assistant message")
        if any(not isinstance(m.get("content"), str) or not m["content"].strip() for m in msgs):
            report.errors.append(f"line {n}: empty or non-string content")
            continue
        tokens = sum(count(m["content"]) + 4 for m in msgs)
        if tokens > max_tokens:
            report.errors.append(f"line {n}: {tokens} tokens exceeds {max_tokens}")
        report.examples += 1
        report.tokens += tokens
    if report.examples < min_examples:
        report.errors.append(f"only {report.examples} valid examples; need at least {min_examples}")
    return report


def estimate_cost(training_tokens: int, epochs: int, usd_per_million: float) -> float:
    return round(training_tokens * epochs * usd_per_million / 1_000_000, 4)
