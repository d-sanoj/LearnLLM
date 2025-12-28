# Linting and formatting with Ruff

Module 03 · Code Quality & Enterprise Project Structure · lesson 3 of 10

**Goal.** Ruff rule sets, per-file ignores, formatter; a test that fails on style violations.

## One fast tool for style and bugs

**Ruff** (first released August 2022 by Astral, written in Rust) replaces a stack of older tools: flake8 and its plugins, isort, pyupgrade and, since the formatter shipped (October 2023), Black. It is fast enough to run on every save.

## Linting versus formatting

- **Linting** finds likely bugs and bad practice: unused imports (`F401`), undefined names (`F821`), mutable default arguments (`B006`).
- **Formatting** is purely cosmetic: line breaks, quotes, trailing commas. `ruff format` is deliberately close to Black's style so teams stop arguing about it.

## Configuring

`ruff.toml` in this lesson selects rule families: `E`/`F` (pycodestyle, pyflakes), `I` (import sorting), `B` (bugbear), `UP` (modern syntax), `SIM` (simplifications). Per-file ignores let tests use `assert` and fixtures freely.

## Code

`bad_style.py.txt` is a deliberately bad file (stored as text so the repository's own lint passes). `test_ruff_clean.py` copies it to a temp directory, runs `ruff check` and asserts specific rule codes fire, then runs `ruff check --fix` and proves the fixable ones disappear. It also lints this lesson's real code and asserts it is clean: the same check CI runs.

The test calls Ruff through `python -m ruff`, so it uses the version pinned in the module's `requirements.txt`.

## Habits

Fix at the source, not with `# noqa`; when you must suppress, name the rule and say why.

## Exercises

1. Enable the `S` (security) rules and see what fires.
2. Add a per-file ignore and test it.

## Run it

```bash
cd course/03-code-quality
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-linting-formatting-ruff
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Ruff first release (Aug 2022)
- Care: Ruff releases fast; pin the version released before the day.
