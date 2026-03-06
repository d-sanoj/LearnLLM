"""Offline prompt regression testing with golden sets and recorded responses."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).parent


@dataclass
class Report:
    version: str
    accuracy: float
    failures: list[str] = field(default_factory=list)
    must_pass_failures: list[str] = field(default_factory=list)


def load_jsonl(path: Path) -> list[dict[str, object]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def normalise(output: str) -> str:
    words = re.findall(r"[a-z]+", output.lower())
    return words[0] if words else ""


def evaluate(
    version: str, golden_path: Path = HERE / "golden.jsonl", recordings: Path = HERE / "recordings"
) -> Report:
    golden = load_jsonl(golden_path)
    outputs = {
        str(r["id"]): str(r["output"]) for r in load_jsonl(recordings / f"triage_{version}.jsonl")
    }
    report = Report(version, 0.0)
    correct = 0
    for case in golden:
        cid = str(case["id"])
        if normalise(outputs.get(cid, "")) == case["label"]:
            correct += 1
        else:
            report.failures.append(cid)
            if case.get("must_pass"):
                report.must_pass_failures.append(cid)
    report.accuracy = correct / len(golden)
    return report


def gate(baseline: Report, candidate: Report, tolerance: float = 0.0) -> tuple[bool, str]:
    if candidate.must_pass_failures:
        return False, f"must-pass cases failed: {', '.join(candidate.must_pass_failures)}"
    if candidate.accuracy + tolerance < baseline.accuracy:
        return False, f"accuracy fell from {baseline.accuracy:.0%} to {candidate.accuracy:.0%}"
    return True, f"accuracy {baseline.accuracy:.0%} -> {candidate.accuracy:.0%}"


if __name__ == "__main__":
    old, new = evaluate("1.0.0"), evaluate("1.1.0")
    print(gate(old, new))
