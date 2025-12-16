"""Bounded-concurrency fan-out of simulated LLM calls."""

from __future__ import annotations

import asyncio


async def fake_llm(prompt: str, delay: float = 0.05) -> str:
    await asyncio.sleep(delay)
    if "boom" in prompt:
        raise RuntimeError("provider error")
    return prompt.upper()


async def call_all(
    prompts: list[str],
    limit: int = 5,
    timeout: float = 1.0,
    delay: float = 0.05,
) -> list[str]:
    """Return one result per prompt, in order; failures become ``error: ...`` strings."""
    semaphore = asyncio.Semaphore(limit)

    async def one(prompt: str) -> str:
        async with semaphore:
            try:
                async with asyncio.timeout(timeout):
                    return await fake_llm(prompt, delay)
            except TimeoutError:
                return "error: timeout"
            except RuntimeError as exc:
                return f"error: {exc}"

    return list(await asyncio.gather(*(one(p) for p in prompts)))
