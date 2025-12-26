# 02 · Python for AI Engineering

Modern Python used throughout AI services.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2025-12-15T18:43:44Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/02-python-for-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Modern Python features](01-modern-python/) | Type hints (3.5, Sep 2015), dataclasses (3.7, 2018), match (3.10, 2021) |
| 02 | [Typing, Protocols and generics](02-typing-protocols/) | Protocol (PEP 544, Python 3.8, Oct 2019) |
| 03 | [Data validation with Pydantic v2](03-pydantic-validation/) | Pydantic v2.0 (Jun 30 2023) |
| 04 | [Async Python for I/O-bound work](04-asyncio-basics/) | asyncio (2014), async/await (2015), TaskGroup (3.11, Oct 2022) |
| 05 | [NumPy vectors for ML](05-numpy-vectors/) | NumPy (2006) |
| 06 | [Files, JSON and streaming data](06-data-streaming/) | Generators (PEP 255, 2001), JSON Lines (2013) |
| 07 | [Errors and context managers](07-errors-context-managers/) | with statement (PEP 343, 2006), ExceptionGroup (3.11, Oct 2022) |
