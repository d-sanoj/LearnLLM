# Static typing with mypy

Module 03 · Code Quality & Enterprise Project Structure · lesson 4 of 10

**Goal.** Strict mode, common errors, gradual typing; a test running mypy on the lesson.

## Catching bugs before running

Python is dynamically typed, but **type hints** (PEP 484, 2015) let a checker find mistakes without executing code. **mypy** (Jukka Lehtosalo, first public release 2012; PEP 484 was co-authored with Guido van Rossum and Łukasz Langa) is the reference checker; pyright and others exist too.

## Gradual typing

You can add types a file at a time. The checker only verifies annotated functions by default; `strict = true` turns on the full set of safety flags (`disallow_untyped_defs`, `no_implicit_optional`, `warn_return_any` and more).

## What it catches

- Passing `str` where `int` is expected.
- Forgetting that a value may be `None` (`str | None`).
- Returning the wrong type on one branch.
- Calling a method that does not exist.

These are exactly the errors that surface at 3 a.m. in production otherwise.

## Code

`typed_service.py` is a small, strictly typed service function set. `bad_types.py.txt` contains four deliberate errors. `test_typed_service.py` runs mypy through `python -m mypy` with this lesson's `mypy.ini`, asserts that the good file is clean, and that the bad file produces the expected error codes (`arg-type`, `return-value`, `union-attr`, `attr-defined`).

## Habits

Prefer precise types, avoid `Any`, and treat `# type: ignore` as debt with a comment. Third-party libraries without stubs need `ignore_missing_imports` for that package only.

## Exercises

1. Make one function return `str | None` and fix the caller.
2. Turn on `disallow_any_explicit` and see what breaks.

## Run it

```bash
cd course/03-code-quality
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-static-typing-mypy
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- PEP 484 (2015), mypy 1.x (2023)
- Care: mypy releases often and defaults change between versions: use the version pinned for this module.
