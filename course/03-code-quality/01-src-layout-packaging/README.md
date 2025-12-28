# src layout and pyproject.toml

Module 03 · Code Quality & Enterprise Project Structure · lesson 1 of 10

**Goal.** Package a small service with src layout, PEP 621 metadata and editable installs.

## Why a `src/` layout

A Python project can keep its package at the top level (flat layout) or under `src/` (src layout). The src layout prevents a classic bug: tests passing because they import the package from the *current directory* rather than from the installed copy. With `src/` the package is only importable once it is installed (an editable install is enough), so tests exercise what users will actually get.

## pyproject.toml

Packaging moved from `setup.py` to declarative metadata:

- **PEP 518** (2016) introduced `pyproject.toml` and `[build-system]`; **PEP 517** (2015) defined build backends.
- **PEP 621** (2020, widely adopted in 2021) standardised the `[project]` table: name, version, dependencies, optional dependencies, scripts.
- Tool configuration lives in `[tool.*]` tables (pytest, ruff, mypy).

## The example

This lesson folder is itself a tiny installable project:

```text
01-src-layout-packaging/
  pyproject.toml          # metadata, dependencies, tool config
  src/aiservice/__init__.py
  tests/test_import.py
```

`pyproject.toml` here sets `pythonpath = ["src"]` for pytest so the lesson runs without installing. In a real project you would run `uv pip install -e .` and drop that line.

## Habits

- Declare *runtime* dependencies in `[project] dependencies` and tools in an optional `dev` group.
- Keep the version in one place; `importlib.metadata.version()` reads it back.
- Include a `py.typed` marker if you ship type hints.

## Exercises

1. Add a console script entry under `[project.scripts]`.
2. Install the package with `uv pip install -e .` and remove the `pythonpath` setting.

## Run it

```bash
cd course/03-code-quality
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-src-layout-packaging
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- PEP 517/518 (2015-16), PEP 621 (2021)
