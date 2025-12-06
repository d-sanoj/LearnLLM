# Lesson verification harness

Module 00 · Orientation & Dev Environment · lesson 5 of 5

**Goal.** Script that finds every lesson folder, runs its tests twice and reports pass/fail; Makefile targets.

## Why a harness

The course promises that every lesson's code and tests pass. A promise needs a mechanism. `scripts/verify_lessons.py` finds every lesson folder under `course/`, runs its tests, and prints a summary. Running it **twice** is the repository's definition of "verified": once can pass by accident (state left over from a previous run, an unseeded random number, a missing file that happened to exist).

## How it works

1. A *lesson folder* is any directory under `course/` that contains a `README.md` and at least one `test_*.py` file.
2. For each lesson folder the script runs `python -m pytest -q` **inside that folder**, so sibling imports (`from attention import ...`) work and test names in different lessons never collide.
3. It repeats the whole sweep `--runs N` times (default 2) and exits non-zero if any run failed.

Each module has its own environment (`requirements.txt`), so the script uses whatever interpreter runs it. Activate the module's virtual environment first and pass `--module` to limit the sweep.

```bash
python scripts/verify_lessons.py --module 00-orientation
make verify MODULE=00-orientation
```

## Enterprise habit

This is a tiny version of what CI does: a single entry point (`make verify`) that anyone, or any machine, can run to answer "is the repo healthy?". Keep that entry point boring and fast to explain.

## Exercises

1. Add `--fail-fast` to stop at the first failing lesson.
2. Make the script print the slowest lesson at the end.

## Run it

```bash
cd course/00-orientation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-verify-harness
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- GNU Make (1976), pytest (2010)
