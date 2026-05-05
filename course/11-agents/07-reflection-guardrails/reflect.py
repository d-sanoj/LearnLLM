"""Generate-check-revise loop with deterministic guardrails."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass

Checker = Callable[[str], list[str]]

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
API_KEY = re.compile(r"\b(sk|key)-[A-Za-z0-9]{16,}\b")


def json_checker(required: set[str]) -> Checker:
    def check(text: str) -> list[str]:
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return ["output is not valid JSON"]
        if not isinstance(data, dict):
            return ["output must be a JSON object"]
        return [f"missing field: {f}" for f in sorted(required - data.keys())]

    return check


def pii_checker(text: str) -> list[str]:
    errors = []
    if EMAIL.search(text):
        errors.append("contains an email address")
    if API_KEY.search(text):
        errors.append("contains an API key")
    return errors


class FakeModel:
    """Produces scripted first drafts; revisions fix exactly the reported problems."""

    def __init__(self, drafts: dict[str, str]) -> None:
        self.drafts = drafts
        self.calls = 0

    def generate(self, prompt: str) -> str:
        self.calls += 1
        return self.drafts[prompt]

    def revise(self, text: str, errors: list[str]) -> str:
        self.calls += 1
        for err in errors:
            if err == "output is not valid JSON":
                text = text.strip().rstrip(",") + ("}" if not text.strip().endswith("}") else "")
            elif err.startswith("missing field: "):
                data = json.loads(text)
                data[err.removeprefix("missing field: ")] = "unknown"
                text = json.dumps(data)
            elif err == "contains an email address":
                text = EMAIL.sub("[email removed]", text)
            elif err == "contains an API key":
                text = API_KEY.sub("[key removed]", text)
        return text


@dataclass
class Outcome:
    text: str
    passed: bool
    rounds: int
    first_errors: list[str]


def guarded(prompt: str, model: FakeModel, checkers: list[Checker], max_rounds: int = 2) -> Outcome:
    text = model.generate(prompt)
    errors = [e for c in checkers for e in c(text)]
    first = list(errors)
    rounds = 0
    while errors and rounds < max_rounds:
        text = model.revise(text, errors)
        rounds += 1
        errors = [e for c in checkers for e in c(text)]
    return Outcome(text, not errors, rounds, first)


def fix_rate(outcomes: list[Outcome]) -> float:
    failing = [o for o in outcomes if o.first_errors]
    return sum(o.passed for o in failing) / len(failing) if failing else 1.0
