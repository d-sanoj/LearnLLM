"""Conversation buffer with summarisation, and long-term memory with recency-aware retrieval."""

from __future__ import annotations

import hashlib
import math
import re
from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np


def count_tokens(text: str) -> int:
    return len(text.split())


@dataclass
class ConversationBuffer:
    max_tokens: int
    summarize: Callable[[str, list[str]], str]
    turns: list[str] = field(default_factory=list)
    summary: str = ""

    def add(self, turn: str) -> None:
        self.turns.append(turn)
        evicted = []
        while sum(map(count_tokens, self.turns)) > self.max_tokens and len(self.turns) > 1:
            evicted.append(self.turns.pop(0))
        if evicted:
            self.summary = self.summarize(self.summary, evicted)

    def context(self) -> list[str]:
        head = [f"Summary of earlier conversation: {self.summary}"] if self.summary else []
        return head + self.turns


def fake_summarizer(previous: str, evicted: list[str]) -> str:
    facts = [t.split(":", 1)[1].strip() for t in evicted if t.startswith("user:")]
    return "; ".join(x for x in [previous, *facts] if x)


def embed(text: str, dim: int = 128) -> np.ndarray:
    v = np.zeros(dim)
    for tok in re.findall(r"[a-z0-9]+", text.lower()):
        v[int(hashlib.md5(tok.encode()).hexdigest(), 16) % dim] += 1
    n = np.linalg.norm(v)
    return v / n if n else v


@dataclass
class Memory:
    id: int
    text: str
    created: float
    vector: np.ndarray


class LongTermMemory:
    def __init__(self, half_life_days: float = 30.0, recency_weight: float = 0.3) -> None:
        self.items: list[Memory] = []
        self.half_life = half_life_days * 86400
        self.recency_weight = recency_weight

    def write(self, text: str, now: float) -> int:
        mem = Memory(len(self.items) + 1, text, now, embed(text))
        self.items.append(mem)
        return mem.id

    def forget(self, memory_id: int) -> None:
        self.items = [m for m in self.items if m.id != memory_id]

    def recall(self, query: str, now: float, k: int = 2) -> list[str]:
        q = embed(query)

        def score(m: Memory) -> float:
            recency = math.exp(-math.log(2) * (now - m.created) / self.half_life)
            return (1 - self.recency_weight) * float(m.vector @ q) + self.recency_weight * recency

        return [m.text for m in sorted(self.items, key=score, reverse=True)[:k]]
