"""When to prompt, retrieve or fine-tune, with a break-even cost model."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Traits:
    needs_fresh_knowledge: bool
    needs_citations: bool
    style_or_format_consistency: bool
    labelled_examples: int
    prompt_works_well: bool
    high_volume: bool


def recommend(t: Traits) -> list[str]:
    plan = ["prompting"]
    if t.needs_fresh_knowledge or t.needs_citations:
        plan.append("rag")
    wants_tuning = (t.style_or_format_consistency and not t.prompt_works_well) or (
        t.high_volume and t.prompt_works_well
    )
    if wants_tuning and t.labelled_examples >= 200:
        plan.append("fine_tune")
    elif wants_tuning:
        plan.append("collect_data_first")
    return plan


@dataclass(frozen=True)
class CostModel:
    training_cost: float
    big_price_per_1k_tokens: float
    small_price_per_1k_tokens: float
    prompt_tokens_big: int
    prompt_tokens_small: int
    output_tokens: int


def per_request(price: float, prompt: int, output: int) -> float:
    return price * (prompt + output) / 1000


def break_even_requests(c: CostModel) -> int | None:
    big = per_request(c.big_price_per_1k_tokens, c.prompt_tokens_big, c.output_tokens)
    small = per_request(c.small_price_per_1k_tokens, c.prompt_tokens_small, c.output_tokens)
    saving = big - small
    return None if saving <= 0 else math.ceil(c.training_cost / saving)
