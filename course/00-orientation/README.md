# 00 · Orientation & Dev Environment

Set up the course repo, tooling and learning routine.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2025-11-17T15:29:47Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/00-orientation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [How this course works](01-course-map/) | Git (2005), Markdown (2004) |
| 02 | [Python 3.12 + uv environment](02-dev-environment/) | uv first release (Feb 2024), Python 3.12 (Oct 2023) |
| 03 | [Git workflow for a learning repo](03-git-workflow/) | Git (2005), Conventional Commits 1.0 (2019) |
| 04 | [Notebooks vs scripts vs packages](04-notebooks-vs-scripts/) | Project Jupyter (2014) |
| 05 | [Lesson verification harness](05-verify-harness/) | GNU Make (1976), pytest (2010) |
