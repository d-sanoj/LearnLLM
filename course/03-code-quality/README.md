# 03 · Code Quality & Enterprise Project Structure

The standard enterprise Python project: layout, quality gates, config and logging.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2025-12-26T20:52:02Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/03-code-quality
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [src layout and pyproject.toml](01-src-layout-packaging/) | PEP 517/518 (2015-16), PEP 621 (2021) |
| 02 | [Enterprise folder structure](02-enterprise-folder-structure/) | Twelve-Factor App (2011) |
| 03 | [Linting and formatting with Ruff](03-linting-formatting-ruff/) | Ruff first release (Aug 2022) |
| 04 | [Static typing with mypy](04-static-typing-mypy/) | PEP 484 (2015), mypy 1.x (2023) |
| 05 | [Testing with pytest](05-pytest-fundamentals/) | pytest (2010) |
| 06 | [Test design, fakes and coverage](06-test-design-coverage/) | Test pyramid (Cohn, 2009) |
| 07 | [Property-based testing](07-property-based-testing/) | QuickCheck (1999), Hypothesis (2013) |
| 08 | [Configuration and secrets](08-configuration-management/) | Twelve-Factor config (2011), pydantic-settings 2.x (Jun 2023) |
| 09 | [Logging and structured logs](09-structured-logging/) | logging module (Python 2.3, 2003), structlog (2013) |
| 10 | [Pre-commit hooks and the quality gate](10-quality-gate-precommit/) | pre-commit (2014) |
