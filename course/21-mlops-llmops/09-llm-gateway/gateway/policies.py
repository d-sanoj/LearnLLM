"""Routing table, prices, budget ledger and exact-match cache."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any

ROUTES: dict[str, list[str]] = {
    "triage-default": ["provider-a/small", "provider-b/small", "local/tiny"],
    "answer-quality": ["provider-a/large", "provider-b/large"],
}
PRICES_PER_M: dict[
    str, tuple[float, float]
] = {  # (input, output) USD per million tokens, illustrative
    "provider-a/small": (0.15, 0.60),
    "provider-b/small": (0.20, 0.80),
    "local/tiny": (0.0, 0.0),
    "provider-a/large": (2.50, 10.0),
    "provider-b/large": (3.00, 12.0),
}


class RetryableProviderError(Exception):
    """Timeout, 429 or 5xx from a provider."""


class BudgetExceeded(Exception):
    pass


def cost(deployment: str, prompt_tokens: int, completion_tokens: int) -> float:
    pin, pout = PRICES_PER_M[deployment]
    return (prompt_tokens * pin + completion_tokens * pout) / 1e6


@dataclass
class Ledger:
    budgets: dict[str, float]
    spent: dict[str, float] = field(default_factory=lambda: defaultdict(float))

    def check(self, tenant: str) -> None:
        if self.spent[tenant] >= self.budgets.get(tenant, 0.0):
            raise BudgetExceeded(f"tenant {tenant} has used its daily budget")

    def charge(self, tenant: str, amount: float) -> None:
        self.spent[tenant] += amount


@dataclass
class ExactCache:
    store: dict[str, Any] = field(default_factory=dict)

    @staticmethod
    def key(tenant: str, model: str, messages: list[dict[str, str]]) -> str:
        return hashlib.sha256(
            json.dumps([tenant, model, messages], sort_keys=True).encode()
        ).hexdigest()

    def get(self, k: str) -> Any | None:
        return self.store.get(k)

    def set(self, k: str, value: Any) -> None:
        self.store[k] = value
