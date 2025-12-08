"""Parse user stories and check them for testability."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

STORY_RE = re.compile(
    r"^As an? (?P<role>.+?), I want (?P<want>.+?) so that (?P<benefit>.+?)\.?$", re.IGNORECASE
)
VAGUE = (
    "fast",
    "easy",
    "easily",
    "better",
    "user-friendly",
    "robust",
    "simple",
    "etc",
    "quickly",
    "efficient",
)


@dataclass
class Story:
    role: str
    want: str
    benefit: str
    scenarios: list[tuple[str, str, str]] = field(default_factory=list)


def parse_story(text: str) -> Story:
    match = STORY_RE.match(text.strip())
    if not match:
        raise ValueError("expected 'As a <role>, I want <goal> so that <benefit>'")
    return Story(match["role"], match["want"], match["benefit"])


def parse_scenario(text: str) -> tuple[str, str, str]:
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    keys = ("given", "when", "then")
    if len(lines) != 3 or [ln.split()[0].lower() for ln in lines] != list(keys):
        raise ValueError("scenario needs exactly Given, When, Then lines in order")
    return tuple(ln.split(None, 1)[1] for ln in lines)  # type: ignore[return-value]


def check_story(story: Story) -> list[str]:
    problems: list[str] = []
    words = set(re.findall(r"[a-z-]+", f"{story.want} {story.benefit}".lower()))
    vague = [w for w in VAGUE if w in words]
    if vague:
        problems.append(f"vague words: {', '.join(vague)}")
    if not story.scenarios:
        problems.append("no acceptance scenario")
    return problems


if __name__ == "__main__":
    s = parse_story("As a support agent, I want tickets auto-labelled so that I can triage quickly")
    print(check_story(s))
