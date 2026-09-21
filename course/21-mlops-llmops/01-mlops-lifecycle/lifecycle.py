"""MLOps maturity checklist, scoring and debt smell detection."""

from __future__ import annotations

PRACTICES: dict[str, int] = {
    # level 1: reproducible and tracked
    "datasets_versioned": 1,
    "experiments_tracked": 1,
    "prompts_versioned": 1,
    "eval_set_exists": 1,
    "artifacts_in_registry": 1,
    # level 2: automated and gated
    "ci_runs_evals": 2,
    "automated_deploy_with_gate": 2,
    "canary_or_shadow_releases": 2,
    "quality_monitoring": 2,
    "cost_monitoring": 2,
    "retrain_or_reeval_triggers": 2,
}


def maturity(in_place: set[str]) -> tuple[int, list[str]]:
    unknown = in_place - set(PRACTICES)
    if unknown:
        raise KeyError(f"unknown practices: {sorted(unknown)}")
    level = 0
    for lvl in (1, 2):
        needed = {p for p, level_of in PRACTICES.items() if level_of == lvl}
        if needed <= in_place:
            level = lvl
        else:
            return level, sorted(needed - in_place)
    return level, []


SMELLS = {
    "prompts in code without version": lambda p: p.get("prompts_location") == "inline"
    and not p.get("prompt_versions"),
    "no evaluation gate before deploy": lambda p: not p.get("eval_gate"),
    "undeclared consumers of model output": lambda p: bool(p.get("consumers_unknown")),
    "configuration sprawl": lambda p: p.get("config_files", 0) > 10,
    "unpinned model id": lambda p: str(p.get("model", "")).endswith(("latest", "-preview")),
}


def debt_smells(project: dict[str, object]) -> list[str]:
    return [name for name, check in SMELLS.items() if check(project)]
