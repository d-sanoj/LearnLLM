# 18 · Architecture Design for an App Service

Designing and documenting an application service architecture.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-08-14T14:35:19Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/18-app-architecture
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Architecture drivers and quality attributes](01-quality-attributes/) | ISO/IEC 25010 (2011), ATAM (SEI, 2000) |
| 02 | [Documenting with C4 and arc42](02-documenting-c4-arc42/) | C4 model (Brown), arc42 (2005), Mermaid (2014) |
| 03 | [Architecture styles compared](03-architecture-styles/) | Architecture style literature (2000s) |
| 04 | [Integration and API styles](04-integration-styles/) | gRPC open source (Feb 2015), GraphQL (Sep 2015) |
| 05 | [Data architecture](05-data-architecture/) | pgvector (2021) |
| 06 | [Review, fitness functions and evolution](06-architecture-evolution/) | Building Evolutionary Architectures (2017) |
