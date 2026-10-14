# Scaffold and quality gates

Module 23 · Capstone: AI Support Platform · lesson 3 of 22

**Goal.** src layout, lint, types, tests and pre-commit wired for the capstone.

## A project that is green from the first commit

The scaffold sets up everything later lessons rely on, using the tooling from modules 02 and 03:

- **src layout:** code in `src/support_platform/`, tests in `tests/`, so tests import the package the way users do.
- **`pyproject.toml`:** metadata, pinned runtime dependencies, a `dev` extra (pytest, ruff, mypy), and tool settings: pytest uses `pythonpath = ["src", "."]` so no install is needed to run tests; ruff selects the same rules as the course; mypy uses `mypy_path = "src"`.
- **Settings:** `config.py` uses **pydantic-settings** so every option can come from environment variables (`SP_DATABASE_URL`, `SP_ENV`), with typed defaults for local development.
- **Makefile:** `make check` runs ruff, the formatter check, mypy and pytest: the same gate CI runs (lesson 18).
- **Pre-commit:** the repository's `.pre-commit-config.yaml` (module 03) already runs ruff and mypy on staged files.

`tests/test_smoke.py` proves the package imports, reports its version and reads settings from the environment.

## Exercises

1. Add a `make dev` target that starts uvicorn with reload once the app exists (lesson 09).
2. Add coverage reporting to `make check` and set a minimum for `src/`.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Layout and tooling (this course)
