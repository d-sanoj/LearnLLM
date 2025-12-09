"""Risk scoring and requirement-to-milestone coverage."""

from __future__ import annotations

from dataclasses import dataclass, field

import yaml

MOSCOW = ("must", "should", "could", "wont")


@dataclass
class Risk:
    name: str
    likelihood: int  # 1-5
    impact: int  # 1-5
    owner: str = "unassigned"
    mitigation: str = ""

    def __post_init__(self) -> None:
        for value in (self.likelihood, self.impact):
            if not 1 <= value <= 5:
                raise ValueError("likelihood and impact must be 1-5")

    @property
    def score(self) -> int:
        return self.likelihood * self.impact


def ranked(risks: list[Risk]) -> list[Risk]:
    return sorted(risks, key=lambda r: (-r.score, r.name))


def above(risks: list[Risk], threshold: int) -> list[Risk]:
    return [r for r in ranked(risks) if r.score >= threshold]


@dataclass
class Plan:
    requirements: dict[str, str]  # name -> moscow label
    milestones: dict[str, list[str]] = field(default_factory=dict)  # milestone -> requirements

    def uncovered_musts(self) -> list[str]:
        covered = {r for reqs in self.milestones.values() for r in reqs}
        for label in self.requirements.values():
            if label not in MOSCOW:
                raise ValueError(f"unknown MoSCoW label: {label}")
        return sorted(
            n for n, label in self.requirements.items() if label == "must" and n not in covered
        )


def load_risks(text: str) -> list[Risk]:
    """Load a risk register from YAML: a list of mappings with Risk field names."""
    data = yaml.safe_load(text) or []
    if not isinstance(data, list):
        raise ValueError("risk register must be a YAML list")
    return [Risk(**item) for item in data]


if __name__ == "__main__":
    for r in ranked(
        [Risk("provider outage", 3, 4), Risk("cost overrun", 4, 3), Risk("typo", 1, 1)]
    ):
        print(r.score, r.name)
