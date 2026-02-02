# Pre-commit hooks and the quality gate

Module 03 · Code Quality & Enterprise Project Structure · lesson 10 of 10

**Goal.** One command runs ruff, mypy and pytest; pre-commit enforces it before every commit.

## One command, every time

Quality checks only help if they always run. The **quality gate** is a single command that runs formatting checks, lint, type checks and tests in order, failing on the first problem. Developers run it locally; CI runs the same command, so "works on my machine" and "passes in CI" mean the same thing.

## pre-commit

**pre-commit** (Anthony Sottile, 2014) runs hooks from a `.pre-commit-config.yaml` on the files you are about to commit. Install once with `pre-commit install`; Git then runs the hooks automatically. Hooks pin a specific `rev`, so the whole team uses identical tool versions.

This repository's root `.pre-commit-config.yaml` (added in this lesson) runs:

- basic hygiene hooks (trailing whitespace, end-of-file newline, large files, merge-conflict markers);
- Ruff lint and format;
- mypy on the Python sources.

Heavy checks, such as the full test suite, belong in the quality gate and in CI rather than in every commit.

## Code

`quality_gate.py` defines the ordered steps (`ruff check`, `ruff format --check`, `mypy`, `pytest`), runs them through an injectable runner, stops at the first failure and prints a summary. The tests use a fake runner, then parse the real `.pre-commit-config.yaml` to assert that every hook has a pinned `rev`. The repository `Makefile` gains `lint` and `check` targets in this commit.

## Exercises

1. Add a `--fast` flag that skips pytest.
2. Add a hook that rejects commits with a `TODO` without a ticket number.

## Run it

```bash
cd course/03-code-quality
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 10-quality-gate-precommit
python quality_gate.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- pre-commit (2014)
