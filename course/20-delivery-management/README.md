# 20 · Delivery & Project Management

Running the work: agile practice, roadmaps, branching, releases and metrics.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-09-09T17:30:49Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/20-delivery-management
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Agile in practice: Scrum and Kanban](01-agile-scrum-kanban/) | Scrum Guide (2010), Kanban (Anderson, 2010) |
| 02 | [Roadmaps, OKRs and prioritisation](02-roadmaps-okrs/) | RICE (Intercom, 2016), OKR book (2018) |
| 03 | [Branching, code review and CODEOWNERS](03-branching-code-review/) | GitFlow (Jan 2010), CODEOWNERS (2017) |
| 04 | [Release management and SemVer](04-release-management/) | SemVer 2.0.0 (2013) |
| 05 | [Delivery metrics and postmortems](05-delivery-metrics-postmortems/) | Accelerate / DORA (Mar 2018), blameless postmortems (2012) |
