"""Plan-and-execute with validation, result references and replanning."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any, Protocol

from pydantic import BaseModel, Field


class PlanStep(BaseModel):
    tool: str
    args: dict[str, str] = Field(default_factory=dict)
    purpose: str = ""


class Plan(BaseModel):
    steps: list[PlanStep] = Field(min_length=1, max_length=8)


REF = re.compile(r"\{step_(\d+)\}")


def validate_plan(plan: Plan, tools: set[str]) -> list[str]:
    errors = []
    for i, step in enumerate(plan.steps, start=1):
        if step.tool not in tools:
            errors.append(f"step {i}: unknown tool {step.tool}")
        for value in step.args.values():
            for ref in REF.findall(value):
                if not 1 <= int(ref) < i:
                    errors.append(f"step {i}: reference to step {ref} is not an earlier step")
    return errors


def resolve(args: dict[str, str], results: list[Any]) -> dict[str, str]:
    return {k: REF.sub(lambda m: str(results[int(m.group(1)) - 1]), v) for k, v in args.items()}


class Planner(Protocol):
    def plan(self, goal: str) -> Plan: ...
    def replan(self, goal: str, done: list[tuple[PlanStep, Any]], error: str) -> Plan: ...


class StepFailed(Exception):
    pass


def run(
    goal: str, planner: Planner, tools: dict[str, Callable[..., Any]], max_replans: int = 2
) -> tuple[list[Any], int]:
    plan = planner.plan(goal)
    done: list[tuple[PlanStep, Any]] = []
    replans = 0
    while True:
        if errors := validate_plan(plan, set(tools)):
            raise ValueError("; ".join(errors))
        try:
            for step in plan.steps:
                results = [r for _, r in done]
                done.append((step, tools[step.tool](**resolve(step.args, results))))
            return [r for _, r in done], replans
        except Exception as e:
            if replans >= max_replans:
                raise StepFailed(str(e)) from e
            replans += 1
            plan = planner.replan(goal, done, str(e))
