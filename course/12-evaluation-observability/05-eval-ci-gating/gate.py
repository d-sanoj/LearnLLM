"""Fail the build when evaluation results regress."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class GateConfig:
    min_pass_rate: float = 0.85
    max_regression: float = 0.02
    max_p95_latency_s: float = 3.0
    pinned: set[str] = field(default_factory=set)


@dataclass
class GateResult:
    ok: bool
    reasons: list[str]
    newly_failing: list[str]
    newly_passing: list[str]

    def markdown(self) -> str:
        lines = [f"**Eval gate: {'PASS' if self.ok else 'FAIL'}**"]
        lines += [f"- {r}" for r in self.reasons]
        if self.newly_failing:
            lines.append("Newly failing: " + ", ".join(self.newly_failing))
        if self.newly_passing:
            lines.append("Newly passing: " + ", ".join(self.newly_passing))
        return "\n".join(lines)


def pass_rate(cases: dict[str, bool]) -> float:
    return sum(cases.values()) / len(cases)


def check(current: dict[str, Any], baseline: dict[str, Any], cfg: GateConfig) -> GateResult:
    cur, base = current["cases"], baseline["cases"]
    reasons = []
    rate, base_rate = pass_rate(cur), pass_rate(base)
    if rate < cfg.min_pass_rate:
        reasons.append(f"pass rate {rate:.2f} below threshold {cfg.min_pass_rate:.2f}")
    if base_rate - rate > cfg.max_regression:
        reasons.append(f"pass rate regressed from {base_rate:.2f} to {rate:.2f}")
    p95 = current.get("metrics", {}).get("latency_p95_s", 0.0)
    if p95 > cfg.max_p95_latency_s:
        reasons.append(f"p95 latency {p95:.2f}s above {cfg.max_p95_latency_s:.2f}s")
    reasons += [f"pinned case {c} failed" for c in sorted(cfg.pinned) if not cur.get(c, False)]
    newly_failing = sorted(c for c in cur if base.get(c) and not cur[c])
    newly_passing = sorted(c for c in cur if cur[c] and c in base and not base[c])
    return GateResult(not reasons, reasons, newly_failing, newly_passing)


def main(argv: list[str]) -> int:
    current = json.loads(Path(argv[0]).read_text())
    baseline = json.loads(Path(argv[1]).read_text())
    cfg = GateConfig(pinned=set(baseline.get("pinned", [])))
    result = check(current, baseline, cfg)
    print(result.markdown())
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
