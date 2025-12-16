# Async Python for I/O-bound work

Module 02 · Python for AI Engineering · lesson 4 of 7

**Goal.** async/await, gather, semaphores, timeouts and TaskGroup, simulating concurrent LLM calls.

## Why async matters for LLM apps

Calling a model takes seconds, mostly waiting on the network. With **asyncio** one thread can have many calls in flight. The `asyncio` module arrived in Python 3.4 (2014); `async`/`await` syntax in 3.5 (2015); `asyncio.run` in 3.7 (2018); `asyncio.TaskGroup` and `asyncio.timeout` in 3.11 (October 2022).

Concepts:

- A **coroutine** (`async def`) is a function that can pause at `await`.
- `asyncio.gather` runs coroutines concurrently and collects results in order.
- A **semaphore** limits concurrency, which respects provider rate limits.
- `asyncio.timeout()` cancels slow work.
- Blocking code (a CPU loop, `time.sleep`) freezes *every* task: use `asyncio.to_thread` for it.

## Code

`concurrent_calls.py` simulates an LLM call with `asyncio.sleep`. `call_all` runs many prompts with bounded concurrency and per-call timeouts, returning either an answer or an error string for each, so one failure does not lose the rest. The tests measure that 10 calls of 50 ms with a limit of 5 take about two rounds, not ten.

Tests use the `pytest-asyncio` plugin with the `@pytest.mark.asyncio` marker.

## Exercises

1. Replace `gather` with `TaskGroup` and compare the failure behaviour.
2. Add jittered delays to the fake call.

## Run it

```bash
cd course/02-python-for-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-asyncio-basics
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- asyncio (2014), async/await (2015), TaskGroup (3.11, Oct 2022)
