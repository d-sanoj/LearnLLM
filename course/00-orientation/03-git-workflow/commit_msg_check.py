"""Validate a commit message's first line against Conventional Commits."""

from __future__ import annotations

import re
import sys

TYPES = ("feat", "fix", "docs", "test", "refactor", "chore", "style", "perf", "build", "ci")
PATTERN = re.compile(rf"^(?P<type>{'|'.join(TYPES)})(\((?P<scope>[a-z0-9._/-]+)\))?(?P<breaking>!)?: (?P<summary>\S.*)$")
MAX_LEN = 72


def check(message: str) -> list[str]:
    """Return a list of problems; empty means the message is valid."""
    first = message.strip().splitlines()[0] if message.strip() else ""
    problems: list[str] = []
    if not first:
        return ["message is empty"]
    if len(first) > MAX_LEN:
        problems.append(f"first line is {len(first)} characters (max {MAX_LEN})")
    if not PATTERN.match(first):
        problems.append("first line must look like 'type(scope): summary'")
    return problems


def main(argv: list[str]) -> int:
    msg = " ".join(argv)
    problems = check(msg)
    for p in problems:
        print(f"error: {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
