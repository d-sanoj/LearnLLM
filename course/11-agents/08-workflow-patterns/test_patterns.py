import asyncio
import time
from collections.abc import Callable

import pytest

from patterns import (
    GateFailed,
    chain,
    evaluate_optimise,
    orchestrate,
    parallel_sections,
    route,
    vote,
)


def test_chain_with_gate() -> None:
    steps: list[Callable[[str], str]] = [str.strip, str.upper, lambda s: s + "!"]
    assert chain("  hi ", steps) == "HI!"
    with pytest.raises(GateFailed):
        chain("  hi ", steps, gate=lambda i, t: len(t) < 3)


def test_route() -> None:
    def classify(t: str) -> str:
        return "billing" if "refund" in t else "other"

    handlers = {"billing": lambda t: "billing team", "general": lambda t: "general team"}
    assert route("refund please", classify, handlers, "general") == ("billing", "billing team")
    assert route("hello", classify, handlers, "general") == ("general", "general team")


async def slow_upper(s: str) -> str:
    await asyncio.sleep(0.1)
    return s.upper()


def test_parallel_sections_are_concurrent() -> None:
    start = time.perf_counter()
    out = asyncio.run(parallel_sections(["a", "b", "c", "d", "e"], slow_upper))
    assert out == ["A", "B", "C", "D", "E"]
    assert time.perf_counter() - start < 0.35


def test_vote_majority() -> None:
    async def noisy(p: str) -> str:
        return "42" if not p.endswith("#3") else "41"

    assert asyncio.run(vote("answer?", noisy, n=5)) == ("42", 0.8)


def test_orchestrator_workers() -> None:
    result = asyncio.run(
        orchestrate("a,b,c", lambda t: t.split(","), slow_upper, lambda rs: "+".join(rs))
    )
    assert result == "A+B+C"


def test_evaluator_optimiser() -> None:
    def generate(task: str, feedback: str) -> str:
        return task + (" with tests" if "tests" in feedback else "")

    def evaluate(draft: str) -> str | None:
        return None if "tests" in draft else "add tests"

    assert evaluate_optimise("code", generate, evaluate) == ("code with tests", 2)
    assert evaluate_optimise("x", lambda t, f: t, lambda d: "never ok", max_rounds=3) == ("x", 3)
