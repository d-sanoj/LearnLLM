"""A small pricing module used to demonstrate pytest features."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from decimal import Decimal


def currency_symbol() -> str:
    return os.environ.get("CURRENCY_SYMBOL", "$")


def parse_amount(text: str) -> Decimal:
    cleaned = text.strip().lstrip(currency_symbol()).replace(",", "")
    try:
        value = Decimal(cleaned)
    except ArithmeticError as exc:
        raise ValueError(f"not an amount: {text!r}") from exc
    if value < 0:
        raise ValueError("amount must not be negative")
    return value


def apply_discount(price: Decimal, percent: int) -> Decimal:
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    return (price * (100 - percent) / 100).quantize(Decimal("0.01"))


@dataclass
class Cart:
    items: list[tuple[str, Decimal]] = field(default_factory=list)

    def add(self, name: str, price: Decimal) -> None:
        self.items.append((name, price))

    def total(self, discount_percent: int = 0) -> Decimal:
        return apply_discount(sum((p for _, p in self.items), Decimal(0)), discount_percent)
