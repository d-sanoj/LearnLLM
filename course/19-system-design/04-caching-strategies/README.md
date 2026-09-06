# Caching I: strategies

Module 19 · System Design for AI Services · lesson 4 of 12

**Goal.** Cache-aside, write-through, TTL and LRU with hit-rate simulation.

## Not doing the same work twice

| Pattern | Read path | Write path | Trade-off |
|---|---|---|---|
| **Cache-aside** (lazy loading) | App checks cache; on miss reads DB and fills cache | App writes DB, then **deletes** the cache key | Simple; first read after a change is a miss; small race window |
| **Write-through** | Reads hit cache | App writes cache and DB together | Cache always fresh; writes slower; caches data nobody reads |
| **Write-behind** | Reads hit cache | Cache acknowledges, DB written later | Fast writes; risk of loss on crash |

**Expiry and eviction.** A **TTL** bounds staleness. When memory is full, an eviction policy picks victims: **LRU** (least recently used) is the common default; LFU keeps popular items.

**Hit rate** is the metric that matters. Popularity in real traffic is skewed (roughly Zipf-distributed), which is why a cache holding 10 % of items can serve well over half of requests.

**Redis** (first released in 2009) is the usual shared cache. For LLM services, caching applies at several layers: exact prompt → response (lesson 5 goes further with semantic matching), embeddings of documents, retrieval results and provider-side prompt caching.

## Code

`cache_patterns.py` implements an LRU cache with TTL and an injectable clock, cache-aside and write-through wrappers around a slow store that counts reads, and a Zipf workload simulator that reports hit rate for different cache sizes. Tests check LRU order, TTL expiry, invalidation on write, and that hit rate rises with size and with skew.

## Exercises

1. Implement LFU and compare it with LRU on a workload whose popular set changes halfway.
2. Add stampede protection: only one caller recomputes a missing key while others wait.

## Run it

```bash
cd course/19-system-design
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-caching-strategies
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Redis (2009)
