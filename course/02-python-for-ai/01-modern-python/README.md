# Modern Python features

Module 02 · Python for AI Engineering · lesson 1 of 7

**Goal.** Type hints, dataclasses, enums, pathlib and pattern matching on a document-metadata example.

## Python you will meet in AI codebases

AI libraries are written in modern, typed Python. This lesson covers the features the rest of the course relies on, using one running example: metadata about documents.

- **Type hints** (PEP 484, Python 3.5, 2015) document what a function takes and returns. Tools such as mypy check them; the interpreter ignores them.
- **Dataclasses** (3.7, 2018) generate `__init__`, `__repr__` and equality. `frozen=True` makes instances immutable and hashable; `slots=True` (3.10) saves memory.
- **Enums** name a closed set of values so typos become errors.
- **pathlib** treats paths as objects: `Path("docs").rglob("*.md")`.
- **Structural pattern matching** (`match`, 3.10, October 2021) selects on the *shape* of data.
- **f-strings** (3.6) and the `X | None` union syntax (3.10).

## Code

`modern_python.py` defines a frozen `DocMeta` dataclass, a `Kind` enum, `scan(root)` which finds documents with pathlib, and `describe()` which uses `match` to give each kind its own summary.

The course targets **Python 3.12** (October 2023), pinned in the repository's `.python-version`.

## Exercises

1. Add a `Kind.NOTEBOOK` for `.ipynb` files and extend `describe`.
2. Make `scan` skip hidden directories.

## Run it

```bash
cd course/02-python-for-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-modern-python
python modern_python.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Type hints (3.5, Sep 2015), dataclasses (3.7, 2018), match (3.10, 2021)
