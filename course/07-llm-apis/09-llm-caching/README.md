# Caching LLM calls

Module 07 · Calling LLM APIs · lesson 9 of 9

**Goal.** Exact-match response cache and prompt-caching concepts with hit-rate stats.

## Do not pay twice for the same answer

Two different kinds of caching matter for LLM applications.

### 1. Application response cache

If the same request (model, messages, parameters) arrives again, return the stored answer. This saves the whole cost and latency of the call. Rules:

- The key must include **everything that affects the output**: model, every message, temperature, tools, response format. Hash a canonical JSON form.
- Cache only **deterministic** requests (temperature 0) unless repeated answers are acceptable.
- Give entries a **TTL** and a size limit (LRU eviction); invalidate when the prompt version changes.
- Never share cached answers across users if they may contain personal data.

### 2. Provider prompt caching

Providers can reuse the computed attention state (the KV cache from module 05) for a repeated **prompt prefix**. OpenAI announced automatic prompt caching on **1 October 2024** for prompts of 1,024 tokens or more, with discounted input tokens on cache hits; Anthropic launched explicit prompt caching in August 2024. To benefit, put **stable content first** (system prompt, policies, examples) and variable content (the user's question) last.

Semantic caching (reusing answers for *similar* questions) comes in module 19.

## Code

`cache.py` implements `ResponseCache`: canonical keys with SHA-256, TTL with an injectable clock, LRU eviction, a refusal to cache non-deterministic requests by default, and hit/miss statistics. `cached_complete()` wraps any completion function. Tests use a fake clock and a counting fake LLM.

## Exercises

1. Add the prompt-template version to the cache key.
2. Persist the cache to SQLite so it survives restarts.

## Run it

```bash
cd course/07-llm-apis
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 09-llm-caching
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Prompt caching in the OpenAI API (Oct 1 2024)
- Care: Prompt caching announced Oct 1 2024 (verified).

## See also

Compare with your Day 3 prompt-caching notebook (`Notebooks/day3.ipynb`).
