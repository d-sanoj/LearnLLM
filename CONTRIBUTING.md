# Contributing to LearnLLM

Thanks for helping improve the course. Each lesson teaches one concept, so keep changes small and focused.

## Layout

- `course/NN-module/` holds one module; each lesson folder has a `README.md`, code, and `tests/`.
- `course/23-capstone/project/` is the end-to-end capstone service.
- `Notebooks/` holds the original exploration notebooks.

## Before you open a pull request

```bash
make lint                          # style and import checks on shared scripts
make verify MODULE=08-fastapi      # tests for one module, run twice
make check                         # everything
```

- Run `pytest -q` in every lesson you changed, twice.
- Keep `ruff check` and `mypy` clean.
- Don't reference a library feature newer than the versions pinned for that module.
- Never commit secrets, tokens, or personal data (including notebook outputs).

## Pull requests

Fill in the pull request template: what changed and why, how you tested it, and any risk. One concept or fix per PR keeps reviews quick.
