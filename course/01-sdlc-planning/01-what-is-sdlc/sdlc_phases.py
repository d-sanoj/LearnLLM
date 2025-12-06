"""A tiny model of SDLC phases and the artifacts each phase must produce."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Phase:
    name: str
    required_artifacts: tuple[str, ...]


PHASES: tuple[Phase, ...] = (
    Phase("plan", ("charter", "risk register")),
    Phase("requirements", ("requirements document", "acceptance criteria")),
    Phase("design", ("design document", "architecture decision records")),
    Phase("build", ("source code", "unit tests")),
    Phase("test", ("test report", "evaluation report")),
    Phase("release", ("release notes", "rollback plan")),
    Phase("operate", ("runbook", "dashboards")),
)

PHASE_NAMES = tuple(p.name for p in PHASES)


def validate_plan(plan: dict[str, list[str]]) -> dict[str, list[str]]:
    """Return {phase: missing artifacts}; an empty dict means the plan is complete."""
    unknown = [name for name in plan if name not in PHASE_NAMES]
    if unknown:
        raise ValueError(f"unknown phases: {unknown}")
    missing: dict[str, list[str]] = {}
    for phase in PHASES:
        have = {a.lower() for a in plan.get(phase.name, [])}
        gap = [a for a in phase.required_artifacts if a.lower() not in have]
        if gap:
            missing[phase.name] = gap
    return missing


def next_phase(current: str) -> str | None:
    i = PHASE_NAMES.index(current)
    return PHASE_NAMES[i + 1] if i + 1 < len(PHASE_NAMES) else None


if __name__ == "__main__":
    demo = {"plan": ["charter"], "requirements": ["requirements document", "acceptance criteria"]}
    for phase, gap in validate_plan(demo).items():
        print(f"{phase}: missing {', '.join(gap)}")
