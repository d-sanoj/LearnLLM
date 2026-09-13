# 19 · System Design for AI Services

Scalability, caching, queues and limits applied to LLM services, with simulations and tests.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-08-27T14:25:20Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/19-system-design
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Design method and back-of-envelope maths](01-design-method-estimation/) | Latency numbers (Dean, 2009) |
| 02 | [Capacity planning for LLM serving](02-llm-capacity-planning/) | Little's Law (1961) |
| 03 | [Scalability and load balancing](03-scalability-load-balancing/) | Consistent hashing (Karger, 1997) |
| 04 | [Caching I: strategies](04-caching-strategies/) | Redis (2009) |
| 05 | [Caching II: semantic cache](05-semantic-cache/) | GPTCache (Mar 2023) |
| 06 | [Rate limiting](06-rate-limiting/) | Token bucket (1980s) |
| 07 | [Queues and worker pools](07-queues-workers/) | Celery (2009), RQ (2012) |
| 08 | [Batching and continuous batching](08-batching-inference/) | Orca (Jul 2022), vLLM and PagedAttention (2023) |
| 09 | [Streaming at scale](09-streaming-at-scale/) | WebSocket RFC 6455 (Dec 2011) |
| 10 | [Reliability patterns](10-reliability-patterns/) | SRE practices (2016) |
| 11 | [Partitioning, replication and consistency](11-partitioning-consistency/) | CAP (2000/2002), PACELC (2012) |
| 12 | [Design walkthrough: enterprise assistant](12-design-enterprise-assistant/) | Combines the module |
