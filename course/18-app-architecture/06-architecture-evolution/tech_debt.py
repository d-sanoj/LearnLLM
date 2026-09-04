"""A technical debt register ranked by cost of delay over effort."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DebtItem:
    title: str
    interest_per_sprint: float  # hours lost each sprint while unfixed
    effort: float  # hours to fix
    age_sprints: int
    owner: str | None = None
    risk: float = 1.0  # multiplier for security/reliability exposure

    @property
    def score(self) -> float:
        """Cost of delay divided by effort (weighted shortest job first)."""
        return round(self.interest_per_sprint * self.risk / max(self.effort, 0.5), 3)

    @property
    def paid_so_far(self) -> float:
        return self.interest_per_sprint * self.age_sprints


def ranked(items: list[DebtItem]) -> list[DebtItem]:
    return sorted(items, key=lambda i: (-i.score, i.effort))


def hygiene(items: list[DebtItem], max_age: int = 12) -> list[str]:
    out = []
    for i in items:
        if not i.owner:
            out.append(f"{i.title}: no owner")
        if i.age_sprints > max_age:
            out.append(
                f"{i.title}: older than {max_age} sprints ({i.paid_so_far:.0f} h already lost)"
            )
    return out


REGISTER = [
    DebtItem("Prompt templates duplicated in three services", 4, 6, 5, "ml"),
    DebtItem("No retries on LLM calls in triage", 2, 3, 2, "ml", risk=2.0),
    DebtItem("Tickets DB migrations run by hand", 3, 16, 14, None),
    DebtItem("Flaky e2e test on gateway timeouts", 1, 1, 3, "platform"),
]
