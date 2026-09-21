"""Semantic versions, commit classification, next version and changelog rendering."""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import total_ordering

SEMVER = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$"
)
COMMIT = re.compile(r"^(?P<type>\w+)(?:\((?P<scope>[^)]+)\))?(?P<bang>!)?: (?P<desc>.+)$")
SECTIONS = {
    "feat": "Added",
    "fix": "Fixed",
    "perf": "Changed",
    "refactor": "Changed",
    "security": "Security",
}


@total_ordering
@dataclass(frozen=True)
class Version:
    major: int
    minor: int
    patch: int
    pre: tuple[str, ...] = ()

    @classmethod
    def parse(cls, text: str) -> Version:
        m = SEMVER.match(text)
        if not m:
            raise ValueError(f"not a semantic version: {text!r}")
        pre = tuple(m.group(4).split(".")) if m.group(4) else ()
        return cls(int(m.group(1)), int(m.group(2)), int(m.group(3)), pre)

    def __str__(self) -> str:
        base = f"{self.major}.{self.minor}.{self.patch}"
        return base + ("-" + ".".join(self.pre) if self.pre else "")

    def _key(self) -> tuple[object, ...]:
        # A release sorts after its pre-releases; numeric identifiers sort below alphanumeric ones.
        pre_key = tuple((0, int(p), "") if p.isdigit() else (1, 0, p) for p in self.pre)
        return (self.major, self.minor, self.patch, not self.pre, pre_key)

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Version):
            return NotImplemented
        return self._key() < other._key()


def classify(message: str) -> tuple[str, str, bool]:
    first, _, body = message.partition("\n")
    m = COMMIT.match(first.strip())
    if not m:
        return "other", first.strip(), False
    breaking = bool(m.group("bang")) or "BREAKING CHANGE:" in body
    return m.group("type"), m.group("desc"), breaking


def next_version(current: str, messages: list[str]) -> str:
    v = Version.parse(current)
    kinds = [classify(m) for m in messages]
    if any(b for _, _, b in kinds):
        bump = "minor" if v.major == 0 else "major"
    elif any(t == "feat" for t, _, _ in kinds):
        bump = "minor"
    elif any(t in {"fix", "perf", "security"} for t, _, _ in kinds):
        bump = "patch"
    else:
        return str(v)
    if bump == "major":
        return f"{v.major + 1}.0.0"
    if bump == "minor":
        return f"{v.major}.{v.minor + 1}.0"
    return f"{v.major}.{v.minor}.{v.patch + 1}"


def render(version: str, date: str, messages: list[str]) -> str:
    groups: dict[str, list[str]] = {}
    for m in messages:
        kind, desc, breaking = classify(m)
        section = "Breaking" if breaking else SECTIONS.get(kind)
        if section:
            groups.setdefault(section, []).append(desc[0].upper() + desc[1:])
    order = ["Breaking", "Added", "Changed", "Fixed", "Security"]
    lines = [f"## [{version}] - {date}"]
    for section in order:
        if section in groups:
            lines += ["", f"### {section}"] + [
                f"- {d}." if not d.endswith(".") else f"- {d}" for d in groups[section]
            ]
    return "\n".join(lines) + "\n"
