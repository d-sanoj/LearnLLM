# Design method and back-of-envelope maths

Module 19 · System Design for AI Services · lesson 1 of 12

**Goal.** Requirements to estimates; latency numbers and a capacity calculator.

## A repeatable way to design

System design interviews and real design reviews follow the same loop:

1. **Requirements:** functional (what it does) and non-functional (scale, latency, availability, cost, data residency).
2. **Estimates:** users → requests per second → tokens per second → storage and bandwidth. Rough is fine; the goal is the right order of magnitude.
3. **High-level design:** components and data flow (C4 containers, module 18).
4. **Deep dives** on the riskiest parts: for AI services usually model serving, retrieval and cost.
5. **Trade-offs and bottlenecks:** what breaks first at 10× load?

**Latency numbers every programmer should know** (popularised by Jeff Dean's talks around 2009, updated since) anchor estimates: memory reference ~100 ns, SSD random read ~100 µs, round trip within a datacenter ~0.5 ms, cross-continent ~150 ms. LLM calls add a new scale: hundreds of milliseconds to first token and tens of milliseconds per output token.

**Back-of-the-envelope rules:** a day has ~86,400 s (use 10⁵); peak traffic is often 2–3× average; storage = items × size × retention × replication.

## Code

`estimator.py` turns a requirements dictionary into estimates: average and peak requests per second, tokens per second in and out, daily token volume, storage per year with replication, and the end-to-end latency budget of a request path from a table of component latencies. Tests check the arithmetic on a worked example.

## Exercises

1. Estimate an internal assistant for 20,000 employees asking 15 questions per workday.
2. Add egress bandwidth for streamed responses to the estimator.

## Run it

```bash
cd course/19-system-design
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-design-method-estimation
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Latency numbers (Dean, 2009)
