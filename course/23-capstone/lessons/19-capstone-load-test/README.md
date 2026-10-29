# Load testing and tuning

Module 23 · Capstone: AI Support Platform · lesson 19 of 22

**Goal.** Locust scenarios, bottleneck findings and tuning notes using fakes.

## Does it hold up under load?

NFR-1 sets a target: p95 time to first token under 2 s at 20 requests per second. **Locust** (open source since 2011) describes user behaviour in Python: `perf/locustfile.py` defines a `Customer` that mostly asks questions, sometimes streams, checks tickets and hits the health endpoint, with think time between actions. Run it against a deployed environment, never against production without agreement:

```bash
pip install locust
SP_TOKEN=<access token> locust -f perf/locustfile.py --host https://staging.example.com \
  --users 100 --spawn-rate 10 --run-time 10m --headless --csv perf/results
```

On this box there is no deployed environment and Locust is not installed, so `tests/test_perf_smoke.py` runs an **in-process smoke load** with the fake model: a few hundred requests through the real app, checking that latency percentiles stay within a generous bound, that the semantic cache absorbs repeated questions, and that every path the locustfile calls exists in the app. It catches gross regressions (an accidental O(n²) loop, a cache that never hits) in CI; it does not replace a real load test.

`perf/report.md` records the bottlenecks found while profiling the smoke load and the tuning applied, plus what to measure in a real run.

## Exercises

1. Run Locust against a local `docker compose` stack and fill in the results table in `perf/report.md`.
2. Add a step-load shape (`LoadTestShape`) that ramps to find the saturation point.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Locust (2011+)
