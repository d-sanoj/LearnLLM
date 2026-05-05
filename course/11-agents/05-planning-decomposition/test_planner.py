from typing import Any

import pytest

from planner import Plan, PlanStep, StepFailed, resolve, run, validate_plan


def lookup_city(person: str) -> str:
    return {"ana": "Porto", "ben": "Oslo"}[person]


def weather(city: str) -> str:
    if city == "Oslo":
        raise RuntimeError("weather service timeout for Oslo")
    return f"sunny in {city}"


def cached_weather(city: str) -> str:
    return f"snow in {city} (cached)"


TOOLS = {"lookup_city": lookup_city, "weather": weather, "cached_weather": cached_weather}


class FakePlanner:
    def __init__(self, fix: bool = True) -> None:
        self.fix = fix
        self.replans = 0

    def plan(self, goal: str) -> Plan:
        person = goal.split()[-1]
        return Plan(
            steps=[
                PlanStep(tool="lookup_city", args={"person": person}),
                PlanStep(tool="weather", args={"city": "{step_1}"}),
            ]
        )

    def replan(self, goal: str, done: list[tuple[PlanStep, Any]], error: str) -> Plan:
        self.replans += 1
        tool = "cached_weather" if self.fix else "weather"
        return Plan(steps=[PlanStep(tool=tool, args={"city": str(done[0][1])})])


def test_validation() -> None:
    bad = Plan(steps=[PlanStep(tool="weather", args={"city": "{step_2}"}), PlanStep(tool="nuke")])
    assert validate_plan(bad, set(TOOLS)) == [
        "step 1: reference to step 2 is not an earlier step",
        "step 2: unknown tool nuke",
    ]


def test_resolve_references() -> None:
    assert resolve({"q": "weather in {step_1} for {step_2}"}, ["Porto", "Ana"]) == {
        "q": "weather in Porto for Ana"
    }


def test_happy_path_needs_no_replan() -> None:
    results, replans = run("weather for ana", FakePlanner(), TOOLS)
    assert results == ["Porto", "sunny in Porto"]
    assert replans == 0


def test_replan_after_failure() -> None:
    results, replans = run("weather for ben", FakePlanner(), TOOLS)
    assert results[-1] == "snow in Oslo (cached)"
    assert replans == 1


def test_replan_budget() -> None:
    planner = FakePlanner(fix=False)
    with pytest.raises(StepFailed, match="timeout"):
        run("weather for ben", planner, TOOLS, max_replans=2)
    assert planner.replans == 2
