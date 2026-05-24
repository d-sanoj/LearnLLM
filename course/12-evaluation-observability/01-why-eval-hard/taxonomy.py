"""A metric taxonomy and helpers for thinking about LLM evaluation."""

from __future__ import annotations

import random
import statistics
from collections.abc import Callable
from dataclasses import dataclass

TAXONOMY: dict[str, list[str]] = {
    "reference_based": ["exact_match", "token_f1", "embedding_similarity"],
    "reference_free": ["format_valid", "faithfulness", "toxicity"],
    "judgement": ["rubric_llm_judge", "human_review"],
    "operational": ["latency_p95", "cost_per_request", "error_rate"],
}


@dataclass(frozen=True)
class Task:
    has_reference: bool
    structured_output: bool
    uses_retrieval: bool
    open_ended: bool


def recommend_metrics(task: Task) -> list[str]:
    metrics = list(TAXONOMY["operational"])
    if task.has_reference:
        metrics += (
            ["exact_match"] if task.structured_output else ["token_f1", "embedding_similarity"]
        )
    if task.structured_output:
        metrics.append("format_valid")
    if task.uses_retrieval:
        metrics += ["faithfulness", "recall_at_k"]
    if task.open_ended:
        metrics += ["rubric_llm_judge", "human_review"]
    return metrics


@dataclass
class Variance:
    mean: float
    stdev: float
    runs: list[float]


def run_variance(
    system: Callable[[random.Random], float], n_runs: int = 5, seed: int = 0
) -> Variance:
    rng = random.Random(seed)
    runs = [system(rng) for _ in range(n_runs)]
    return Variance(statistics.mean(runs), statistics.stdev(runs) if n_runs > 1 else 0.0, runs)


def noisy_accuracy(rng: random.Random, true_acc: float = 0.8, n_cases: int = 50) -> float:
    return sum(rng.random() < true_acc for _ in range(n_cases)) / n_cases
