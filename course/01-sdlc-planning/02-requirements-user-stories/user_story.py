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
