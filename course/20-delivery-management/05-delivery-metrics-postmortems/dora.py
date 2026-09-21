"""DORA metrics from deployment/incident records and git commit timestamps."""

from __future__ import annotations

import datetime as dt
import subprocess
from dataclasses import dataclass
from pathlib import Path
from statistics import median


@dataclass(frozen=True)
class Deployment:
    at: dt.datetime
    commits: tuple[str, ...]
    failed: bool = False


@dataclass(frozen=True)
class Incident:
    started: dt.datetime
    resolved: dt.datetime


def commit_times(repo: Path) -> dict[str, dt.datetime]:
    out = subprocess.run(
        ["git", "log", "--format=%H %cI"], cwd=repo, capture_output=True, text=True, check=True
    )
    times = {}
    for line in out.stdout.splitlines():
        sha, iso = line.split(" ", 1)
        times[sha] = dt.datetime.fromisoformat(iso)
    return times


def deployment_frequency(deploys: list[Deployment], days: float) -> float:
    return round(len(deploys) / days, 2)


def lead_time_hours(deploys: list[Deployment], commits: dict[str, dt.datetime]) -> float:
    waits = [(d.at - commits[c]).total_seconds() / 3600 for d in deploys for c in d.commits]
    return round(median(waits), 2)


def change_failure_rate(deploys: list[Deployment]) -> float:
    return round(sum(d.failed for d in deploys) / len(deploys), 3)


def time_to_restore_hours(incidents: list[Incident]) -> float:
    return round(median((i.resolved - i.started).total_seconds() / 3600 for i in incidents), 2)


def report(
    deploys: list[Deployment],
    incidents: list[Incident],
    commits: dict[str, dt.datetime],
    days: float,
) -> dict[str, float]:
    return {
        "deploys_per_day": deployment_frequency(deploys, days),
        "lead_time_h": lead_time_hours(deploys, commits),
        "change_failure_rate": change_failure_rate(deploys),
        "time_to_restore_h": time_to_restore_hours(incidents),
    }
