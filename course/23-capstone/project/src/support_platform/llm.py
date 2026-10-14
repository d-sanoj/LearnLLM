"""LLM gateway module: provider port, retries, fallback, cache, budgets and a fake provider."""

from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from typing import Protocol

from tenacity import (
    RetryError,
    Retrying,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential_jitter,
)

Messages = list[dict[str, str]]
PRICES_PER_M: dict[str, tuple[float, float]] = {
    "fake": (0.0, 0.0),
    "small": (0.15, 0.60),
    "large": (2.50, 10.0),
}


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


@dataclass(frozen=True)
class Completion:
    text: str
    prompt_tokens: int
    completion_tokens: int
    provider: str
    cost_usd: float = 0.0
    cached: bool = False


class TransientLLMError(Exception):
    """Timeout, rate limit or server error: safe to retry."""


class BudgetExceeded(Exception):
    pass


class LLMProvider(Protocol):
    name: str
    price_key: str

    def complete(self, messages: Messages, max_tokens: int, temperature: float) -> str: ...

    def stream(self, messages: Messages, max_tokens: int, temperature: float) -> Iterator[str]: ...


IDK = "I don't know based on the help centre."


def extractive_answer(prompt: str) -> str:
    """Answer like a careful model: best-matching source sentence with its citation, or IDK."""
    question = prompt.rsplit("Question:", 1)[-1]
    q = {w for w in re.findall(r"[a-z0-9-]+", question.lower()) if len(w) > 2}
    best, best_score = "", 0.0
    for n, text in re.findall(r"^\[(\d+)\][^\n]*?:: (.+)$", prompt, flags=re.M):
        for sentence in re.split(r"(?<=[.!?])\s+", text):
            words = set(re.findall(r"[a-z0-9-]+", sentence.lower()))
            score = len(q & words) / (len(q) or 1)
            if score > best_score:
                best, best_score = f"{sentence.strip()} [{n}]", score
    return best if best_score > 0 else IDK


@dataclass
class FakeLLM:
    name: str = "fake"
    price_key: str = "fake"
    fail_times: int = 0
    responder: Callable[[str], str] = extractive_answer
    calls: int = 0

    def _maybe_fail(self) -> None:
        self.calls += 1
        if self.fail_times > 0:
            self.fail_times -= 1
            raise TransientLLMError("simulated 503")

    def complete(self, messages: Messages, max_tokens: int, temperature: float) -> str:
        self._maybe_fail()
        return self.responder(messages[-1]["content"])

    def stream(self, messages: Messages, max_tokens: int, temperature: float) -> Iterator[str]:
        self._maybe_fail()
        yield from re.findall(r"\S+\s*", self.responder(messages[-1]["content"]))


@dataclass
class Budget:
    daily_usd: float
    spent: dict[str, float] = field(default_factory=lambda: defaultdict(float))

    def check(self, tenant: str) -> None:
        if self.spent[tenant] >= self.daily_usd:
            raise BudgetExceeded(f"tenant {tenant} reached its daily LLM budget")

    def charge(self, tenant: str, amount: float) -> None:
        self.spent[tenant] += amount


class LLMClient:
    def __init__(
        self,
        providers: list[LLMProvider],
        budget: Budget | None = None,
        max_attempts: int = 3,
        backoff: float = 0.5,
        max_tokens: int = 400,
    ) -> None:
        self.providers, self.budget = providers, budget or Budget(daily_usd=5.0)
        self.max_attempts, self.backoff, self.max_tokens = max_attempts, backoff, max_tokens
        self.cache: dict[str, Completion] = {}
        self.usage: list[tuple[str, Completion]] = []
        self.on_usage: Callable[[str, int, int], None] | None = None  # telemetry hook (lesson 12)

    def _record(self, tenant: str, result: Completion) -> None:
        self.usage.append((tenant, result))
        if self.on_usage is not None and not result.cached:
            self.on_usage(tenant, result.prompt_tokens, result.completion_tokens)

    def _cost(self, provider: LLMProvider, prompt_tokens: int, completion_tokens: int) -> float:
        pin, pout = PRICES_PER_M[provider.price_key]
        return (prompt_tokens * pin + completion_tokens * pout) / 1e6

    def _retrying(self) -> Retrying:
        return Retrying(
            stop=stop_after_attempt(self.max_attempts),
            reraise=False,
            wait=wait_exponential_jitter(
                initial=self.backoff, max=self.backoff * 8, jitter=self.backoff
            ),
            retry=retry_if_exception_type(TransientLLMError),
        )

    def complete(self, tenant: str, messages: Messages, temperature: float = 0.0) -> Completion:
        key = hashlib.sha256(json.dumps([tenant, messages], sort_keys=True).encode()).hexdigest()
        if temperature == 0 and key in self.cache:
            hit = self.cache[key]
            result = Completion(
                hit.text, hit.prompt_tokens, hit.completion_tokens, hit.provider, 0.0, cached=True
            )
            self._record(tenant, result)
            return result
        self.budget.check(tenant)
        prompt_text = "\n".join(m["content"] for m in messages)
        for provider in self.providers:
            try:
                text = self._retrying()(provider.complete, messages, self.max_tokens, temperature)
            except RetryError:
                continue
            pt, ct = estimate_tokens(prompt_text), estimate_tokens(text)
            result = Completion(text, pt, ct, provider.name, self._cost(provider, pt, ct))
            self.budget.charge(tenant, result.cost_usd)
            self._record(tenant, result)
            if temperature == 0:
                self.cache[key] = result
            return result
        raise TransientLLMError("all providers failed")

    def stream(self, tenant: str, messages: Messages, temperature: float = 0.0) -> Iterator[str]:
        self.budget.check(tenant)
        for provider in self.providers:
            try:
                iterator = self._retrying()(
                    lambda p=provider: iter(list(p.stream(messages, self.max_tokens, temperature)))
                )
            except RetryError:
                continue
            pieces: list[str] = []
            for piece in iterator:
                pieces.append(piece)
                yield piece
            text = "".join(pieces)
            pt, ct = (
                estimate_tokens("\n".join(m["content"] for m in messages)),
                estimate_tokens(text),
            )
            result = Completion(text, pt, ct, provider.name, self._cost(provider, pt, ct))
            self.budget.charge(tenant, result.cost_usd)
            self._record(tenant, result)
            return
        raise TransientLLMError("all providers failed")
