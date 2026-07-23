"""Validate the service catalog and compute error budgets."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

REQUIRED = ("owner", "purpose", "kind", "depends_on", "slo")
MINUTES_PER_30_DAYS = 30 * 24 * 60


def load(path: str | Path) -> dict[str, Any]:
    data: dict[str, Any] = yaml.safe_load(Path(path).read_text())
    return data


def error_budget_minutes(availability_pct: float) -> float:
    return round(MINUTES_PER_30_DAYS * (1 - availability_pct / 100), 1)


def validate(cat: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    teams = set(cat.get("teams", []))
    services: dict[str, dict[str, Any]] = cat.get("services", {})
    for name, svc in services.items():
        errors += [f"{name}: missing {f}" for f in REQUIRED if f not in svc]
        if svc.get("owner") not in teams:
            errors.append(f"{name}: unknown owner {svc.get('owner')!r}")
        for dep in svc.get("depends_on", []):
            if dep not in services:
                errors.append(f"{name}: unknown dependency {dep!r}")
        slo = svc.get("slo", {})
        avail = slo.get("availability")
        if not isinstance(avail, int | float) or not 90 <= avail < 100:
            errors.append(f"{name}: availability SLO must be in [90, 100)")
        if svc.get("kind") == "http":
            if "latency_p95_ms" not in slo:
                errors.append(f"{name}: http service needs latency_p95_ms")
            if not svc.get("contract"):
                errors.append(f"{name}: http service needs a contract file")
    errors += _cycles(services)
    return errors


def _cycles(services: dict[str, dict[str, Any]]) -> list[str]:
    seen: set[str] = set()
    path: list[str] = []

    def visit(n: str) -> str | None:
        if n in path:
            return " -> ".join(path[path.index(n) :] + [n])
        if n in seen or n not in services:
            return None
        path.append(n)
        for d in services[n].get("depends_on", []):
            if found := visit(d):
                return found
        path.pop()
        seen.add(n)
        return None

    for n in services:
        if found := visit(n):
            return [f"dependency cycle: {found}"]
    return []


if __name__ == "__main__":
    cat = load(Path(__file__).with_name("service_catalog.yaml"))
    print(validate(cat) or "catalog ok")
    for name, svc in cat["services"].items():
        print(name, error_budget_minutes(svc["slo"]["availability"]), "min/30d")
