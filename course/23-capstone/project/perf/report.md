# Performance report

## Setup
- In-process smoke load (`tests/test_perf_smoke.py`): the real FastAPI app with the hashing embedder and `FakeLLM`,
  driven by `TestClient`, single process. Model latency is therefore not included; it dominates in production.
- Real load test (to run against staging): `perf/locustfile.py`, 100 users, spawn rate 10/s, 10 minutes.

## Bottlenecks found while profiling the smoke load
| Finding | Cause | Change |
|---|---|---|
| First query after ingestion was slow | BM25 index rebuilt on every upsert | Rebuild lazily on the first search after a change (`retrieval.py`) |
| Repeated questions all reached the model | No caching in front of generation | Semantic cache per tenant (lesson 13); cache hits skip retrieval and generation |
| Rate-limit middleware verified tokens twice per request | Separate middleware and dependency | Accepted for now: verification is microseconds next to model latency; revisit if profiling shows otherwise |

## What to measure in the real run
| Metric | Target (NFR-1) | Result |
|---|---|---|
| p95 time to first token, `/ask/stream` | < 2 s at 20 req/s | to be filled from the staging run |
| p95 latency, `/ask` | < 4 s | to be filled |
| Error rate | < 0.1 % | to be filled |
| Semantic-cache hit rate | > 20 % | to be filled |

## Tuning knobs
- uvicorn workers per pod (CPU-bound retrieval) and HPA bounds (lesson 20).
- Retrieval `candidates` (default 20) and reranker on/off.
- Gateway `max_tokens` and model choice per tenant.
