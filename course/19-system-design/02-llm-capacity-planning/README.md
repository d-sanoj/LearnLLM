# Capacity planning for LLM serving

Module 19 · System Design for AI Services · lesson 2 of 12

**Goal.** QPS, tokens per second, concurrency and cost model using Little's Law.

## How many GPUs, how much money

**Little's Law** (John Little, 1961): in a stable system, the average number of requests in flight `L` equals the arrival rate `λ` times the average time in the system `W`:

`L = λ × W`

For LLM services, `W` is long (seconds), so concurrency is high even at modest traffic: 20 requests/s × 6 s per request = **120 concurrent requests** to hold open (connections, memory, KV cache).

**Token throughput.** A request's time is roughly `time_to_first_token + output_tokens / decode_speed`. A serving replica delivers an aggregate output rate (tokens/s across its batch); the number of replicas you need is

`replicas = ceil(peak_output_tokens_per_s / per_replica_tokens_per_s × (1 + headroom))`

**Cost** for an API provider is per token (input and output priced differently, cached input cheaper); for self-hosting it is per GPU-hour, so utilisation decides the effective price per token. A self-hosted replica at 20 % utilisation can cost several times more per token than the same replica at 70 %.

## Code

`capacity.py` computes concurrency with Little's Law, request latency from TTFT and decode speed, replicas needed with headroom, API cost per month with input/output/cached prices, and self-hosted cost per million tokens at a given utilisation, plus the break-even volume between the two. The prices in tests are illustrative parameters, not quotes. Tests check each formula on worked numbers.

## Exercises

1. Add prompt-caching hit rate as a parameter and see how it moves the break-even point.
2. Model a mixed workload: 80 % short chats, 20 % long document summaries.

## Run it

```bash
cd course/19-system-design
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-llm-capacity-planning
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Little's Law (1961)
