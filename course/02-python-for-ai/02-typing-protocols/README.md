# Typing, Protocols and generics

Module 02 · Python for AI Engineering · lesson 2 of 7

**Goal.** Protocol, Generic, TypedDict and static checking with mypy on a pluggable embedder interface.

## Types as design tools

Static typing is most useful at the *boundaries* of a system, where you want to swap implementations: a real embedding model in production, a fake one in tests.

- **Protocol** (PEP 544, Python 3.8, 2019) describes *structural* typing: any class with the right methods qualifies, with no inheritance needed. It is Python's version of an interface.
- **Generics** let a function keep type information: `first(items: list[T]) -> T`. Python 3.12 (October 2023) added the compact syntax `def first[T](items: list[T]) -> T` (PEP 695).
- **TypedDict** (3.8) types dictionaries with known keys, handy for JSON.
- **Literal** (3.8) restricts a value to specific constants.
- **`@runtime_checkable`** lets `isinstance` check a Protocol's method names (not their signatures).

## Code

`typing_protocols.py` defines an `Embedder` Protocol with two implementations (`HashEmbedder`, `LengthEmbedder`), a generic `batch_apply` and a `Chunk` TypedDict. Neither embedder inherits from `Embedder`; mypy still accepts them where an `Embedder` is expected, which is the point.

Run `mypy` on the folder to see the checker agree with the tests.

## Exercises

1. Write a class that does *not* match the Protocol and read mypy's error.
2. Make `Embedder` generic over the input type.

## Run it

```bash
cd course/02-python-for-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-typing-protocols
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Protocol (PEP 544, Python 3.8, Oct 2019)
