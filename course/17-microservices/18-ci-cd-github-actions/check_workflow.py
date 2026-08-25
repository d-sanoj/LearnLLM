"""Offline checks for the course CI workflow."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[3]
WORKFLOW = ROOT / ".github" / "workflows" / "course-ci.yml"


def load(path: Path = WORKFLOW) -> dict[str, Any]:
    raw: dict[Any, Any] = yaml.safe_load(path.read_text())
    if True in raw:  # YAML 1.1 parses the key `on` as boolean True
        raw["on"] = raw.pop(True)
    return {str(k): v for k, v in raw.items()}


def check(doc: dict[str, Any], root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    triggers = doc.get("on", {})
    for event in ("push", "pull_request"):
        if event in triggers and not (triggers[event] or {}).get("paths"):
            errors.append(f"{event}: add path filters")
    if doc.get("permissions") != {"contents": "read"}:
        errors.append("permissions must be read-only (contents: read)")
    if "concurrency" not in doc:
        errors.append("add a concurrency group")
    jobs: dict[str, dict[str, Any]] = doc.get("jobs", {})
    for name, job in jobs.items():
        if "timeout-minutes" not in job:
            errors.append(f"{name}: missing timeout-minutes")
        for step in job.get("steps", []):
            uses = step.get("uses")
            if uses and not re.search(r"@(v\d+(\.\d+)*|[0-9a-f]{40})$", uses):
                errors.append(f"{name}: pin {uses} to a version or SHA")
            run = step.get("run", "")
            for script in re.findall(r"(scripts/[\w./-]+\.py)", run):
                if not (root / script).exists():
                    errors.append(f"{name}: {script} does not exist")
    test = jobs.get("test", {})
    if "fromJSON(needs.changed.outputs.modules)" not in str(
        test.get("strategy", {}).get("matrix", {})
    ):
        errors.append("test matrix must come from the changed-modules job")
    if "changed" not in str(test.get("needs", "")):
        errors.append("test job must need the changed job")
    return errors


if __name__ == "__main__":
    print(check(load()) or "workflow ok")
