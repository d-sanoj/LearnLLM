"""Reference-based scorers and rubric scoring."""

from __future__ import annotations

import math
import re
import string
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass


def normalize(text: str) -> str:
    text = text.lower()
    text = "".join(ch for ch in text if ch not in set(string.punctuation))
    text = re.sub(r"\b(a|an|the)\b", " ", text)
    return " ".join(text.split())


def exact_match(prediction: str, reference: str) -> float:
    return float(normalize(prediction) == normalize(reference))


def token_f1(prediction: str, reference: str) -> float:
    pred, ref = normalize(prediction).split(), normalize(reference).split()
    if not pred or not ref:
        return float(pred == ref)
    common = sum((Counter(pred) & Counter(ref)).values())
    if common == 0:
        return 0.0
    precision, recall = common / len(pred), common / len(ref)
    return 2 * precision * recall / (precision + recall)


def bow_embed(text: str) -> Counter[str]:
    return Counter(normalize(text).split())


def embedding_similarity(a: str, b: str, embed: Callable[[str], Counter[str]] = bow_embed) -> float:
    va, vb = embed(a), embed(b)
    dot = sum(va[k] * vb[k] for k in va)
    na = math.sqrt(sum(v * v for v in va.values()))
    nb = math.sqrt(sum(v * v for v in vb.values()))
    return dot / (na * nb) if na and nb else 0.0


@dataclass
class Criterion:
    name: str
    weight: float
    check: Callable[[str], bool]


def rubric_score(answer: str, rubric: list[Criterion]) -> tuple[float, list[str]]:
    total = sum(c.weight for c in rubric)
    met = [c for c in rubric if c.check(answer)]
    return sum(c.weight for c in met) / total, [c.name for c in rubric if c not in met]
