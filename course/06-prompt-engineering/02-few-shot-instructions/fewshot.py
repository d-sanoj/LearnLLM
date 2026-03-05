"""Dynamic few-shot prompt construction with a token budget."""

from __future__ import annotations

import re
from dataclasses import dataclass

INSTRUCTIONS = (
    "Classify the IT support ticket into exactly one label: {labels}.\n"
    "Answer with the label only.\n"
)


@dataclass(frozen=True)
class Example:
    text: str
    label: str


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def similarity(a: str, b: str) -> float:
    wa, wb = words(a), words(b)
    return len(wa & wb) / len(wa | wb) if wa | wb else 0.0


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def select_examples(pool: list[Example], query: str, k: int) -> list[Example]:
    """Top-k by similarity, preferring to cover new labels; most similar example last."""
    ranked = sorted(pool, key=lambda e: similarity(e.text, query), reverse=True)
    chosen: list[Example] = []
    for e in ranked:  # first pass: one example per label, best first
        if len(chosen) < k and e.label not in {c.label for c in chosen}:
            chosen.append(e)
    for e in ranked:  # second pass: fill remaining slots by similarity
        if len(chosen) < k and e not in chosen:
            chosen.append(e)
    return sorted(chosen, key=lambda e: similarity(e.text, query))


def build_prompt(pool: list[Example], query: str, k: int = 4, max_tokens: int = 300) -> str:
    labels = ", ".join(sorted({e.label for e in pool}))
    header = INSTRUCTIONS.format(labels=labels)
    footer = f"\n### Ticket\n{query}\n### Label\n"
    budget = max_tokens - estimate_tokens(header + footer)
    if budget < 0:
        raise ValueError("budget too small for instructions and input")
    blocks: list[str] = []
    for e in reversed(select_examples(pool, query, k)):  # drop least similar first
        block = f"\n### Ticket\n{e.text}\n### Label\n{e.label}\n"
        if estimate_tokens(block) > budget:
            break
        blocks.insert(0, block)
        budget -= estimate_tokens(block)
    return header + "".join(blocks) + footer
