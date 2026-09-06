# Queues and worker pools

Module 19 · System Design for AI Services · lesson 7 of 12

**Goal.** Producer-consumer, retries, dead-letter queue and backpressure.

## Work that should not happen inside a request

Long LLM jobs (document summaries, batch evaluations, embeddings for a new knowledge base) belong in a **queue** processed by **workers**, the model behind Celery (2009) and RQ (2012):

- **Producer-consumer:** the API enqueues a job and returns a job id; workers pull jobs and store results.
- **Retries with backoff** for transient failures (rate limits, timeouts), with a maximum attempt count.
- **Dead-letter queue (DLQ):** jobs that keep failing go aside for inspection instead of blocking the queue or retrying forever.
- **Backpressure:** a **bounded** queue rejects or delays new work when full, so overload becomes a clear "try later" (`429`/`503`) instead of unbounded memory growth and timeouts for everyone.
- **Visibility timeout / acknowledgements:** a job is only removed after the worker finishes, so a crashed worker's job is retried (at-least-once again, so make jobs idempotent).

## Code

`worker_pool.py` implements an asyncio worker pool with a bounded queue, per-job retries with exponential backoff, a DLQ, permanent vs transient error types, and stats. Tests (AnyIO) cover throughput with several workers, transient failures that eventually succeed, permanent failures going straight to the DLQ, retry exhaustion and backpressure when the queue is full.

## Exercises

1. Add job priorities with `asyncio.PriorityQueue`.
2. Add a per-tenant concurrency cap so one tenant's batch cannot starve others.

## Run it

```bash
cd course/19-system-design
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-queues-workers
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Celery (2009), RQ (2012)
