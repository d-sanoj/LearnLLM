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
