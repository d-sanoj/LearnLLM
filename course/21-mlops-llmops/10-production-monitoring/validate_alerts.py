"""Validate Prometheus alert rules offline, compute burn rates and show instrumentation."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml
from prometheus_client import CollectorRegistry, Counter, Histogram, generate_latest

DURATION = re.compile(r"^\d+[smhd]$")
SEVERITIES = {"page", "ticket"}


def load(path: Path) -> dict[str, Any]:
    doc: dict[str, Any] = yaml.safe_load(path.read_text())
    return doc


def burn_rate(error_ratio: float, slo_percent: float) -> float:
    return round(error_ratio / (1 - slo_percent / 100), 2)


def budget_consumed(rate: float, window_hours: float, period_days: int = 30) -> float:
    """Share of the period's error budget consumed by burning at `rate` for `window_hours`."""
    return round(rate * window_hours / (period_days * 24), 4)


def validate(doc: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    names: set[str] = set()
    for group in doc.get("groups", []):
        for rule in group.get("rules", []):
            name = rule.get("alert", "?")
            if name in names:
                errors.append(f"{name}: duplicate alert name")
            names.add(name)
            if not rule.get("expr"):
                errors.append(f"{name}: missing expr")
            if not DURATION.match(str(rule.get("for", ""))):
                errors.append(f"{name}: 'for' must be a duration like 5m")
            labels, ann = rule.get("labels", {}), rule.get("annotations", {})
            if labels.get("severity") not in SEVERITIES:
                errors.append(f"{name}: severity must be one of {sorted(SEVERITIES)}")
            if not str(ann.get("runbook_url", "")).startswith("https://"):
                errors.append(f"{name}: needs an https runbook_url")
            if not ann.get("summary"):
                errors.append(f"{name}: needs a summary")
            if "Burn" in name:
                expr = rule.get("expr", "")
                slo = float(labels.get("slo", 0))
                budget = round(1 - slo / 100, 6)
                windows = re.findall(r"\[(\d+[mh])\]", expr)
                factors = {
                    float(f) for f in re.findall(r"\(([\d.]+) \* ([\d.]+)\)", expr) for f in [f[1]]
                }
                if len(set(windows)) < 2:
                    errors.append(f"{name}: burn-rate alerts need a long and a short window")
                if factors != {budget}:
                    errors.append(f"{name}: thresholds must use the SLO budget {budget}")
    return errors


def instrumented_metrics(statuses: list[int], latencies: list[float]) -> str:
    registry = CollectorRegistry()
    requests = Counter("triage_requests", "Triage requests", ["status"], registry=registry)
    ttft = Histogram(
        "triage_ttft_seconds",
        "Time to first token",
        buckets=(0.25, 0.5, 1, 2, 4),
        registry=registry,
    )
    for s in statuses:
        requests.labels(status=str(s)).inc()
    for v in latencies:
        ttft.observe(v)
    return generate_latest(registry).decode()
