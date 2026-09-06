# Batching and continuous batching

Module 19 · System Design for AI Services · lesson 8 of 12

**Goal.** Static vs continuous batching scheduler simulation; throughput vs latency.

## Why batching dominates LLM serving cost

A GPU decoding one sequence is mostly waiting on memory bandwidth; decoding 32 sequences together costs little more per step. So servers batch requests. How they batch matters:

- **Static batching:** collect a batch, run it until **every** sequence finishes, then start the next batch. Short requests wait for the longest one; new arrivals wait for the whole batch.
- **Continuous (iteration-level) batching:** introduced by **Orca** (OSDI, July 2022) and made standard by **vLLM** with **PagedAttention** (paper September 2023): the scheduler adds and removes sequences at **every decoding step**. Finished sequences free their slot immediately and waiting requests join the running batch.

PagedAttention stores the KV cache in fixed-size blocks, like virtual memory pages, which removes fragmentation and lets more sequences fit, which in turn means bigger batches.

The trade-off: larger batches raise **throughput** (tokens/s) but each step gets a bit slower, raising per-token **latency**. Servers expose this as maximum batch size and token budgets per step.

## Code

`batch_scheduler.py` simulates both schedulers step by step with a simple cost model (`step_time = base + per_seq × batch_size`), given arrivals with prompt and output lengths. It reports throughput, mean and p95 end-to-end latency and mean time to first token. Tests check that continuous batching improves throughput and latency on mixed-length workloads, that both produce every token, and the throughput/latency trade-off as batch size grows.

## Exercises

1. Add a KV-cache memory limit in tokens and make the continuous scheduler admit requests only when they fit.
2. Add prefill cost proportional to prompt length and see how chunked prefill would help.

## Run it

```bash
cd course/19-system-design
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-batching-inference
python batch_scheduler.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Orca (Jul 2022), vLLM and PagedAttention (2023)
