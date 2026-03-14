"""Token estimates, cost accounting from a price table, and a budget guard."""

from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

import tiktoken

PRICES_FILE = Path(__file__).with_name("prices.json")


@lru_cache(maxsize=1)
def _encoding() -> tiktoken.Encoding:
    return tiktoken.get_encoding("o200k_base")


def estimate_tokens(text: str) -> int:
    return len(_encoding().encode(text))


@dataclass(frozen=True)
class Usage:
    model: str
    input_tokens: int
    output_tokens: int


def load_prices(path: Path = PRICES_FILE) -> dict[str, object]:
    data: dict[str, object] = json.loads(path.read_text())
    return data


def cost_of(usage: Usage, prices: dict[str, object]) -> Decimal:
    models = prices["models"]
    assert isinstance(models, dict)
    if usage.model not in models:
        raise KeyError(f"no price for model {usage.model!r}")
    unit = Decimal(str(prices["unit_tokens"]))
    p = models[usage.model]
    return (
        usage.input_tokens * Decimal(p["input"]) + usage.output_tokens * Decimal(p["output"])
    ) / unit


class BudgetExceeded(Exception):
    pass


class BudgetGuard:
    def __init__(self, limit: Decimal, prices: dict[str, object]) -> None:
        self.limit = limit
        self.prices = prices
        self.spent_by_tag: dict[str, Decimal] = defaultdict(Decimal)

    @property
    def spent(self) -> Decimal:
        return sum(self.spent_by_tag.values(), Decimal(0))

    def check(self, model: str, prompt: str, max_output_tokens: int) -> None:
        worst_case = cost_of(Usage(model, estimate_tokens(prompt), max_output_tokens), self.prices)
        if self.spent + worst_case > self.limit:
            raise BudgetExceeded(
                f"spent {self.spent}, call could cost up to {worst_case}, limit {self.limit}"
            )

    def record(self, usage: Usage, tag: str = "default") -> Decimal:
        cost = cost_of(usage, self.prices)
        self.spent_by_tag[tag] += cost
        return cost
