"""Workflow patterns: chaining, routing, parallelisation, orchestrator-workers, evaluator-optimiser."""

from __future__ import annotations

import asyncio
from collections import Counter
from collections.abc import Awaitable, Callable

Step = Callable[[str], str]
AsyncLLM = Callable[[str], Awaitable[str]]


class GateFailed(Exception):
    pass


def chain(text: str, steps: list[Step], gate: Callable[[int, str], bool] | None = None) -> str:
    for i, step in enumerate(steps):
        text = step(text)
        if gate and not gate(i, text):
            raise GateFailed(f"gate failed after step {i}")
    return text


def route(text: str, classify: Step, handlers: dict[str, Step], default: str) -> tuple[str, str]:
    label = classify(text)
    handler = handlers.get(label, handlers[default])
    return label if label in handlers else default, handler(text)


async def parallel_sections(sections: list[str], llm: AsyncLLM) -> list[str]:
    return list(await asyncio.gather(*(llm(s) for s in sections)))


async def vote(prompt: str, llm: AsyncLLM, n: int = 5) -> tuple[str, float]:
    answers = await asyncio.gather(*(llm(f"{prompt}#{i}") for i in range(n)))
    winner, count = Counter(answers).most_common(1)[0]
    return winner, count / n


async def orchestrate(
    task: str, plan: Callable[[str], list[str]], worker: AsyncLLM, merge: Callable[[list[str]], str]
) -> str:
    subtasks = plan(task)
    results = await asyncio.gather(*(worker(s) for s in subtasks))
    return merge(list(results))


def evaluate_optimise(
    task: str,
    generate: Callable[[str, str], str],
    evaluate: Callable[[str], str | None],
    max_rounds: int = 3,
) -> tuple[str, int]:
    feedback = ""
    draft = ""
    for round_ in range(1, max_rounds + 1):
        draft = generate(task, feedback)
        critique = evaluate(draft)
        if critique is None:
            return draft, round_
        feedback = critique
    return draft, max_rounds
