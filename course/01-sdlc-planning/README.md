# 01 · SDLC & Planning Fundamentals

Software lifecycle, requirements, design docs and estimation before any code.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2025-11-28T18:41:05Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/01-sdlc-planning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [What is the SDLC?](01-what-is-sdlc/) | Waterfall paper (1970), Agile Manifesto (Feb 2001), DevOps (2009) |
| 02 | [Requirements and user stories](02-requirements-user-stories/) | User stories (XP, 1999), INVEST (2003), Gherkin/Cucumber (2008) |
| 03 | [Non-functional requirements and SLOs](03-nfr-slos/) | Google SRE book (2016) |
| 04 | [Design docs and ADRs](04-design-docs-adrs/) | ADRs (Nygard, Nov 2011) |
| 05 | [Estimation and forecasting](05-estimation/) | Planning poker (2002), Monte Carlo method (1940s) |
| 06 | [Risks, scope and milestones](06-risks-scope-milestones/) | MoSCoW (1994) |
