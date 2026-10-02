"""Dependency policy checks, pip-audit report parsing and bandit runs."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

REQ = re.compile(r"^([A-Za-z0-9_.\-\[\]]+)\s*(==\s*[\w.+!]+)?")


def check_requirements(text: str, require_hashes: bool = False) -> list[str]:
    problems = []
    lines = text.replace("\\\n", " ").splitlines()
    for raw in lines:
        line = raw.split("#", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        m = REQ.match(line)
        name = m.group(1) if m else line
        if not m or not m.group(2):
            problems.append(f"{name}: not pinned with ==")
        if require_hashes and "--hash=sha256:" not in line:
            problems.append(f"{name}: missing --hash")
    return problems


def summarise_pip_audit(report: dict[str, Any]) -> list[dict[str, str]]:
    """Flatten `pip-audit --format json` output into one row per vulnerability."""
    rows = []
    for dep in report.get("dependencies", []):
        for v in dep.get("vulns", []):
            rows.append(
                {
                    "package": dep["name"],
                    "version": dep["version"],
                    "id": v["id"],
                    "fix": ", ".join(v.get("fix_versions", [])) or "none",
                }
            )
    return rows


def pip_audit_command(requirements: Path) -> list[str]:
    return [
        sys.executable,
        "-m",
        "pip_audit",
        "-r",
        str(requirements),
        "--format",
        "json",
        "--strict",
    ]


def run_bandit(folder: Path) -> list[dict[str, Any]]:
    proc = subprocess.run(
        [sys.executable, "-m", "bandit", "-r", str(folder), "-f", "json", "-q"],
        capture_output=True,
        text=True,
    )
    results: list[dict[str, Any]] = json.loads(proc.stdout)["results"]
    return [
        {"test_id": r["test_id"], "severity": r["issue_severity"], "line": r["line_number"]}
        for r in results
    ]
