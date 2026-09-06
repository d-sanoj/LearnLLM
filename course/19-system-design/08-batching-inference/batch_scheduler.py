"""Simulate static vs continuous batching for LLM decoding."""

from __future__ import annotations

import random
from dataclasses import dataclass

import numpy as np


@dataclass
class Request:
    id: int
    arrival: float
    output_tokens: int
    first_token_at: float | None = None
    done_at: float | None = None
    generated: int = 0


def workload(n: int = 200, rate: float = 1.5, seed: int = 0) -> list[Request]:
    rng = random.Random(seed)
    t, reqs = 0.0, []
    for i in range(n):
        t += rng.expovariate(rate)
        length = rng.choice(
            [rng.randint(10, 60), rng.randint(200, 500)]
        )  # mix of short and long answers
        reqs.append(Request(i, t, length))
    return reqs


def step_time(batch: int, base: float = 0.02, per_seq: float = 0.0015) -> float:
    return base + per_seq * batch


def _run(reqs: list[Request], max_batch: int, continuous: bool) -> list[Request]:
    pending = sorted(reqs, key=lambda r: r.arrival)
    running: list[Request] = []
    now, i = 0.0, 0
    while i < len(pending) or running:
        can_admit = continuous or not running
        if can_admit:
            while i < len(pending) and pending[i].arrival <= now and len(running) < max_batch:
                running.append(pending[i])
                i += 1
        if not running:
            now = pending[i].arrival
            continue
        now += step_time(len(running))
        for r in running:
            r.generated += 1
            if r.first_token_at is None:
                r.first_token_at = now
            if r.generated == r.output_tokens:
                r.done_at = now
        running = [r for r in running if r.done_at is None]
    return reqs


def simulate(reqs: list[Request], max_batch: int = 32, continuous: bool = True) -> dict[str, float]:
    fresh = [Request(r.id, r.arrival, r.output_tokens) for r in reqs]
    done = _run(fresh, max_batch, continuous)
    end = max(r.done_at or 0 for r in done)
    latency = np.array([(r.done_at or 0) - r.arrival for r in done])
    ttft = np.array([(r.first_token_at or 0) - r.arrival for r in done])
    tokens = sum(r.generated for r in done)
    return {
        "tokens": float(tokens),
        "throughput_tps": round(tokens / (end - done[0].arrival), 1),
        "mean_latency_s": round(float(latency.mean()), 3),
        "p95_latency_s": round(float(np.percentile(latency, 95)), 3),
        "mean_ttft_s": round(float(ttft.mean()), 3),
    }


if __name__ == "__main__":
    w = workload()
    print("static    ", simulate(w, continuous=False))
    print("continuous", simulate(w, continuous=True))
