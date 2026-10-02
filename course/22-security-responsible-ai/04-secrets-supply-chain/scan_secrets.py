"""Pattern and entropy based secret scanning."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

RULES = {
    "aws_access_key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "github_token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36}\b"),
    "openai_style_key": re.compile(r"\bsk-[A-Za-z0-9_-]{32,}\b"),
    "private_key": re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "password_assignment": re.compile(
        r"(?i)\b(password|passwd|secret)\s*[:=]\s*['\"][^'\"]{6,}['\"]"
    ),
}
CANDIDATE = re.compile(r"['\"]([A-Za-z0-9+/=_-]{24,})['\"]")
ALLOW = re.compile(r"(?i)example|dummy|placeholder|changeme|xxxx")


def entropy(s: str) -> float:
    counts = {c: s.count(c) for c in set(s)}
    return -sum(n / len(s) * math.log2(n / len(s)) for n in counts.values())


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str


def scan_text(text: str, path: str = "<text>", min_entropy: float = 4.0) -> list[Finding]:
    findings = []
    for i, line in enumerate(text.splitlines(), 1):
        if ALLOW.search(line) or "pragma: allowlist secret" in line:
            continue
        hit = next((name for name, rx in RULES.items() if rx.search(line)), None)
        if hit is None and any(entropy(m) >= min_entropy for m in CANDIDATE.findall(line)):
            hit = "high_entropy_string"
        if hit:
            findings.append(Finding(path, i, hit))
    return findings


def scan_paths(
    root: Path, suffixes: tuple[str, ...] = (".py", ".yaml", ".yml", ".toml", ".json", ".md")
) -> list[Finding]:
    findings: list[Finding] = []
    for f in sorted(root.rglob("*")):
        if (
            f.is_file()
            and (f.suffix in suffixes or f.name.startswith(".env"))
            and ".git" not in f.parts
        ):
            findings += scan_text(f.read_text(errors="ignore"), str(f.relative_to(root)))
    return findings
