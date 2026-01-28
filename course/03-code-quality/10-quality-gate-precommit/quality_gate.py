"""Run the project's checks in order and stop at the first failure."""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass

Runner = Callable[[Sequence[str]], int]


@dataclass(frozen=True)
class Step:
    name: str
    command: tuple[str, ...]


STEPS: tuple[Step, ...] = (
    Step("lint", (sys.executable, "-m", "ruff", "check", ".")),
    Step("format", (sys.executable, "-m", "ruff", "format", "--check", ".")),
    Step("types", (sys.executable, "-m", "mypy", ".")),
    Step("tests", (sys.executable, "-m", "pytest", "-q")),
)


def subprocess_runner(command: Sequence[str]) -> int:
    return subprocess.run(command).returncode
