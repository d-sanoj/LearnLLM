# Design walkthrough: enterprise assistant

Module 19 · System Design for AI Services · lesson 12 of 12

**Goal.** End-to-end design of an enterprise assistant with a capacity model and diagrams.

## Putting the module together

The exercise: design an **internal enterprise assistant** that answers employees' questions from company documents (HR policies, engineering wikis, IT runbooks), with citations, respecting document permissions, for 30,000 employees.

`design_doc.md` walks through the method from lesson 1:

1. Requirements, functional and non-functional (permissions, latency, cost, data residency).
2. Estimates, computed with `capacity_model.py`.
3. High-level architecture as a Mermaid container diagram.
4. Deep dives: permission-aware retrieval, model serving and caching, ingestion.
5. Reliability, cost controls and the bottlenecks at 10× scale.
6. Decisions and open questions.

It reuses everything from this module: Little's Law for concurrency, semantic caching (with permission scopes), rate limits per user and per department, continuous-batching serving if self-hosted, fallback chains across providers, and tenant-style isolation applied to document permissions.

## Code

`capacity_model.py` encodes the assistant's workload assumptions and computes peak QPS, concurrency, tokens per second, the effect of the semantic-cache hit rate on model load, API cost per month, self-hosted replica count, index size in GB and the latency budget. Tests check the numbers quoted in the design doc so that the doc and the model cannot drift apart.

## Exercises

1. Double the employee count and add a second region; update the doc's numbers.
2. Write the ADR choosing between API and self-hosted serving at your estimated volume.

## Run it

```bash
cd course/19-system-design
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 12-design-enterprise-assistant
python capacity_model.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Combines the module
