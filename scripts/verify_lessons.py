"""Run every lesson's tests (twice by default) and summarise the result."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def find_lessons(course_dir: Path, module: str | None = None) -> list[Path]:
    """Directories with a README.md and at least one test_*.py (project folders included)."""
    found: list[Path] = []
    for readme in sorted(course_dir.rglob("README.md")):
        folder = readme.parent
        if module and module not in folder.relative_to(course_dir).parts[:1]:
            continue
        if any(part.startswith(".") or part == "node_modules" for part in folder.parts):
            continue
        if any(folder.glob("test_*.py")):
            found.append(folder)
    return found


def run_lesson(folder: Path) -> bool:
    proc = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=folder, capture_output=True, text=True)
    return proc.returncode == 0


def verify(course_dir: Path, runs: int = 2, module: str | None = None) -> dict[Path, list[bool]]:
    results: dict[Path, list[bool]] = {f: [] for f in find_lessons(course_dir, module)}
    for _ in range(runs):
        for folder in results:
            results[folder].append(run_lesson(folder))
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--course", type=Path, default=Path(__file__).resolve().parent.parent / "course")
    parser.add_argument("--runs", type=int, default=2)
    parser.add_argument("--module", default=None, help="module folder name, e.g. 00-orientation")
    args = parser.parse_args(argv)
    results = verify(args.course, args.runs, args.module)
    bad = [f for f, r in results.items() if not all(r)]
    for folder, outcome in results.items():
        mark = "ok  " if all(outcome) else "FAIL"
        print(f"{mark} {folder.relative_to(args.course)} {outcome}")
    print(f"{len(results) - len(bad)}/{len(results)} lessons passed {args.runs} runs")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
