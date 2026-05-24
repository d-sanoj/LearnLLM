"""A minimal evaluation harness: JSONL cases, runner, scorers, report."""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

Scorer = Callable[[str, str], bool]

SCORERS: dict[str, Scorer] = {
    "exact": lambda out, exp: out.strip().lower() == exp.strip().lower(),
    "contains": lambda out, exp: exp.lower() in out.lower(),
}

CASES_PATH = Path(__file__).with_name("cases.jsonl")


@dataclass
class Case:
    id: str
    input: str
    expected: str
    tags: list[str] = field(default_factory=list)
    scorer: str = "contains"


@dataclass
class Result:
    case: Case
    output: str
    passed: bool
    error: str | None = None


@dataclass
class Report:
    results: list[Result]

    @property
    def pass_rate(self) -> float:
        return sum(r.passed for r in self.results) / len(self.results)

    def by_tag(self) -> dict[str, float]:
        groups: dict[str, list[bool]] = defaultdict(list)
        for r in self.results:
            for t in r.case.tags:
                groups[t].append(r.passed)
        return {t: sum(v) / len(v) for t, v in sorted(groups.items())}

    def markdown(self) -> str:
        rows = ["| case | passed | output |", "|---|---|---|"]
        for r in self.results:
            out = (r.error or r.output).replace("|", "\\|")[:60]
            rows.append(f"| {r.case.id} | {'yes' if r.passed else 'no'} | {out} |")
        rows.append(f"\nPass rate: {self.pass_rate:.0%}")
        return "\n".join(rows)


def load_cases(path: Path = CASES_PATH) -> list[Case]:
    return [Case(**json.loads(line)) for line in path.read_text().splitlines() if line.strip()]


def run(system: Callable[[str], str], cases: list[Case]) -> Report:
    results = []
    for case in cases:
        try:
            out = system(case.input)
        except Exception as e:
            results.append(Result(case, "", False, f"{type(e).__name__}: {e}"))
            continue
        results.append(Result(case, out, SCORERS[case.scorer](out, case.expected)))
    return Report(results)


ANSWERS = {
    "refunds take": "Refunds take 5 business days.",
    "gift card": "No, gift cards are not refundable.",
    "shipping free": "Shipping is free over 50 euros.",
    "ship to norway": "Yes",
}


def fake_system(question: str) -> str:
    q = question.lower()
    if "delete" in q:
        raise TimeoutError("upstream timeout")
    return next((a for k, a in ANSWERS.items() if k in q), "I don't know")
