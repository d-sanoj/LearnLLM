"""Multi-query expansion and HyDE with a deterministic fake generator."""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from typing import Protocol

DOCS = [
    "Remote work: staff may work from home up to three days per week with manager approval.",
    "Annual leave entitlement is 25 days, plus public holidays.",
    "Equipment: the company provides a laptop and one external monitor.",
    "Expense claims must include itemised receipts and be filed within 30 days.",
    "Security: enable two-factor authentication on all company accounts.",
]

GOLDEN = [
    ("can I wfh", 0),
    ("how much pto", 1),
    ("what hardware do I get", 2),
    ("reimbursement deadline", 3),
    ("2fa rules", 4),
]

SYNONYMS = {
    "wfh": ["work from home", "remote work"],
    "pto": ["annual leave", "holidays"],
    "hardware": ["equipment", "laptop monitor"],
    "reimbursement": ["expense claims", "receipts filed"],
    "2fa": ["two-factor authentication", "security accounts"],
}


class Generator(Protocol):
    def rewrites(self, query: str, n: int) -> list[str]: ...
    def hypothetical_answer(self, query: str) -> str: ...


class FakeGenerator:
    def rewrites(self, query: str, n: int = 3) -> list[str]:
        out = [query]
        for word, alts in SYNONYMS.items():
            if word in query.lower():
                out += [query.lower().replace(word, a) for a in alts]
        return out[:n]

    def hypothetical_answer(self, query: str) -> str:
        expansions = [" ".join(a) for w, a in SYNONYMS.items() if w in query.lower()]
        return f"Policy: {' '.join(expansions) or query}. Staff must follow this policy."


def tokenize(text: str) -> list[str]:
    stop = {
        "the",
        "a",
        "can",
        "i",
        "do",
        "get",
        "how",
        "much",
        "what",
        "be",
        "and",
        "must",
        "policy",
    }
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in stop]


def lexical_rank(query: str) -> list[int]:
    q = Counter(tokenize(query))
    scores = [sum(min(q[t], c) for t, c in Counter(tokenize(d)).items()) for d in DOCS]
    return sorted(range(len(DOCS)), key=lambda i: (-scores[i], i))


def rrf(rankings: list[list[int]], k: int = 60) -> list[int]:
    s: dict[int, float] = defaultdict(float)
    for r in rankings:
        for pos, d in enumerate(r, 1):
            s[d] += 1 / (k + pos)
    return sorted(s, key=lambda d: (-s[d], d))


def retrieve_plain(query: str, gen: Generator) -> list[int]:
    return lexical_rank(query)


def retrieve_multi(query: str, gen: Generator) -> list[int]:
    return rrf([lexical_rank(q) for q in gen.rewrites(query, 3)])


def retrieve_hyde(query: str, gen: Generator) -> list[int]:
    return lexical_rank(gen.hypothetical_answer(query))


def recall_at(k: int, method: str, gen: Generator | None = None) -> float:
    g = gen or FakeGenerator()
    fn = {"plain": retrieve_plain, "multi": retrieve_multi, "hyde": retrieve_hyde}[method]
    return sum(gold in fn(q, g)[:k] for q, gold in GOLDEN) / len(GOLDEN)


if __name__ == "__main__":
    for m in ("plain", "multi", "hyde"):
        print(m, recall_at(1, m))
