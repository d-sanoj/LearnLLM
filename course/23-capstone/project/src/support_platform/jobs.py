"""In-process job queue with idempotency keys, retries and a dead-letter list."""

from __future__ import annotations

import itertools
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


class TransientJobError(Exception):
    pass


@dataclass
class Job:
    id: int
    kind: str
    payload: dict[str, Any]
    key: str
    attempts: int = 0
    status: str = "queued"  # queued | done | dead
    error: str = ""
    result: Any = None


@dataclass
class JobQueue:
    max_attempts: int = 3
    jobs: dict[int, Job] = field(default_factory=dict)
    _by_key: dict[str, int] = field(default_factory=dict)
    _ids: itertools.count[int] = field(default_factory=lambda: itertools.count(1))

    def enqueue(self, kind: str, payload: dict[str, Any], key: str) -> Job:
        if key in self._by_key:
            return self.jobs[self._by_key[key]]
        job = Job(next(self._ids), kind, payload, key)
        self.jobs[job.id], self._by_key[key] = job, job.id
        return job

    @property
    def dead_letter(self) -> list[Job]:
        return [j for j in self.jobs.values() if j.status == "dead"]

    def run_pending(self, handlers: dict[str, Callable[..., Any]]) -> dict[str, int]:
        counts = {"done": 0, "retried": 0, "dead": 0}
        for job in [j for j in self.jobs.values() if j.status == "queued"]:
            while job.status == "queued":
                job.attempts += 1
                try:
                    job.result = handlers[job.kind](**job.payload)
                    job.status = "done"
                    counts["done"] += 1
                except TransientJobError as exc:
                    job.error = str(exc)
                    if job.attempts >= self.max_attempts:
                        job.status = "dead"
                        counts["dead"] += 1
                    else:
                        counts["retried"] += 1
                except Exception as exc:  # permanent failure: no point retrying
                    job.error, job.status = f"{type(exc).__name__}: {exc}", "dead"
                    counts["dead"] += 1
        return counts
