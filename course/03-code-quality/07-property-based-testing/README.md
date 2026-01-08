# Property-based testing

Module 03 · Code Quality & Enterprise Project Structure · lesson 7 of 10

**Goal.** Hypothesis strategies and invariants on chunking and normalisation helpers.

## Let the computer find your edge cases

Example-based tests check the inputs you thought of. **Property-based testing** states a rule that must hold for *all* inputs and lets a library generate hundreds of them, then **shrinks** a failure to the smallest example. It began with **QuickCheck** (Haskell, Claessen and Hughes, 1999/2000). **Hypothesis** (David MacIver, first released 2013) brings it to Python.

## Finding properties

- **Round trip**: `decode(encode(x)) == x`.
- **Invariant**: the output of `chunk(text)` always joins back to the original.
- **Idempotence**: `normalize(normalize(x)) == normalize(x)`.
- **Oracle**: compare a fast implementation to a slow, obviously correct one.
- **Bounds**: no chunk longer than the limit.

## Code

`text_utils.py` has `normalize_whitespace`, `chunk_text` (fixed-size chunks with overlap) and a `slugify`. `test_text_utils.py` states properties with `@given` and strategies such as `st.text()` and `st.integers(min_value=...)`, plus two ordinary example tests so the properties have concrete anchors.

## Using it in practice

Hypothesis stores failing examples in a local `.hypothesis/` database, which is git-ignored here. Use `@settings(max_examples=...)` to tune cost, and `@example(...)` to pin a past bug as a permanent regression test.

Property tests are especially good for **text processing**, the heart of RAG ingestion later in the course.

## Exercises

1. Break `chunk_text` on purpose (drop the last chunk) and read the shrunk counterexample.
2. Add a property for `slugify` idempotence.

## Run it

```bash
cd course/03-code-quality
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-property-based-testing
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- QuickCheck (1999), Hypothesis (2013)
