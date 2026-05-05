# 11 · Agents & Tool Calling

Agent loops, tools, memory and protocols, built without heavy frameworks first.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-05-04T14:10:53Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/11-agents
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [What is an agent?](01-what-is-an-agent/) | ReAct (Oct 2022), Building effective agents (Dec 19 2024) |
| 02 | [Tool schemas and registry](02-tool-schemas-registry/) | JSON Schema 2020-12 (Dec 2020) |
