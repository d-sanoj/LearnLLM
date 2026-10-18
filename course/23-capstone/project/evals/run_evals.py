"""Golden-set evaluation for the Q&A pipeline; exits 1 when a threshold is missed."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from support_platform.api.qa import QAService
from support_platform.app import build_container
from support_platform.auth import ROLE_SCOPES, Principal

GOLDEN = Path(__file__).with_name("golden.jsonl")
THRESHOLDS = {
    "retrieval_recall": 0.9,
    "citation_accuracy": 0.85,
    "refusal_accuracy": 0.9,
    "groundedness": 0.9,
}


def load(path: Path = GOLDEN) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _grounded(answer: str, sources: list[str]) -> bool:
    words = set(re.findall(r"[a-z0-9-]+", re.sub(r"\[\d+\]", "", answer.lower())))
    src = set(re.findall(r"[a-z0-9-]+", " ".join(sources).lower()))
    return bool(words) and len(words & src) / len(words) >= 0.8


def evaluate(qa: QAService, items: list[dict[str, Any]], k: int = 4) -> dict[str, Any]:
    answerable = [i for i in items if i["source"]]
    recall = citations = refusals_ok = grounded = answered = 0
    failures = []
    for item in items:
        p = Principal("eval", item["tenant"], "customer", frozenset(ROLE_SCOPES["customer"]))
        hits = qa.retriever.search(item["tenant"], item["question"], k=k)
        resp = qa.answer(p, item["question"])
        expected_refusal = item["source"] is None
        refusals_ok += resp.refused == expected_refusal
        if item["source"]:
            recall += item["source"] in [h.record.source for h in hits]
            ok = any(c.source == item["source"] for c in resp.citations)
            citations += ok
            if not ok:
                failures.append(item["id"])
        elif not resp.refused:
            failures.append(item["id"])
        if not resp.refused:
            answered += 1
            grounded += _grounded(resp.answer, [h.record.text for h in hits])
    metrics = {
        "retrieval_recall": round(recall / len(answerable), 3),
        "citation_accuracy": round(citations / len(answerable), 3),
        "refusal_accuracy": round(refusals_ok / len(items), 3),
        "groundedness": round(grounded / answered, 3) if answered else 0.0,
    }
    return {
        "metrics": metrics,
        "failures": failures,
        "passed": all(metrics[m] >= t for m, t in THRESHOLDS.items()),
    }


def main() -> int:
    report = evaluate(build_container().qa, load())
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
