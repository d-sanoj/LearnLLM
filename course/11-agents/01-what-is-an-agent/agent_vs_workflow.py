"""The same task as a fixed workflow and as a ReAct-style agent."""

from __future__ import annotations

import re
from collections.abc import Callable

CALENDAR = {"next_meeting": {"title": "Quarterly review", "city": "Lisbon"}}
WEATHER = {"Lisbon": "sunny, 24°C", "Oslo": "snow, -3°C"}


def next_meeting(_: str = "") -> str:
    m = CALENDAR["next_meeting"]
    return f"{m['title']} in {m['city']}"


def weather(city: str) -> str:
    return WEATHER.get(city.strip(), "unknown")


TOOLS: dict[str, Callable[[str], str]] = {"next_meeting": next_meeting, "weather": weather}


def workflow() -> str:
    """Predefined path: step 1 calendar, step 2 weather."""
    city = CALENDAR["next_meeting"]["city"]
    return f"It will be {weather(city)} in {city}."


class ScriptedLLM:
    """Returns pre-written ReAct turns in order; stands in for a real model."""

    def __init__(self, turns: list[str]) -> None:
        self.turns = list(turns)
        self.calls = 0

    def __call__(self, transcript: str) -> str:
        self.calls += 1
        return self.turns.pop(0) if self.turns else "Thought: I am not sure what to do."


ACTION = re.compile(r"Action: (\w+)\[(.*)\]")
FINAL = re.compile(r"Final Answer: (.*)")


def react_agent(goal: str, llm: Callable[[str], str], max_steps: int = 5) -> tuple[str | None, str]:
    transcript = f"Goal: {goal}\n"
    for _ in range(max_steps):
        step = llm(transcript)
        transcript += step + "\n"
        if m := FINAL.search(step):
            return m.group(1), transcript
        if m := ACTION.search(step):
            tool, arg = m.groups()
            obs = TOOLS[tool](arg) if tool in TOOLS else f"error: unknown tool {tool}"
            transcript += f"Observation: {obs}\n"
    return None, transcript


SCRIPT = [
    "Thought: I need to know where the next meeting is.\nAction: next_meeting[]",
    "Thought: The meeting is in Lisbon. Now the weather.\nAction: weather[Lisbon]",
    "Thought: I have everything.\nFinal Answer: It will be sunny, 24°C in Lisbon.",
]

if __name__ == "__main__":
    print("workflow:", workflow())
    answer, log = react_agent("Weather at my next meeting?", ScriptedLLM(SCRIPT))
    print(log)
