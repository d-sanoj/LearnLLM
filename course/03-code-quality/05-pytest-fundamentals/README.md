# Testing with pytest

Module 03 · Code Quality & Enterprise Project Structure · lesson 5 of 10

**Goal.** Fixtures, parametrize, markers, tmp_path, monkeypatch.

## Tests as executable documentation

**pytest** (created by Holger Krekel; the project began as `py.test` in 2004–2005 and pytest 1.0 was released in 2009) is the standard Python test runner. Compared with `unittest` it needs less boilerplate: plain functions, plain `assert`, and rich failure output.

## The toolbox

- **Discovery**: files named `test_*.py`, functions named `test_*`.
- **Fixtures** (`@pytest.fixture`) provide setup and teardown and are injected by argument name. Put shared ones in `conftest.py`.
- **`parametrize`** runs one test over many inputs.
- **`pytest.raises`** asserts an exception, with `match=` for the message.
- **`tmp_path`** gives a unique temporary directory; **`monkeypatch`** changes env vars, attributes or the working directory and undoes it afterwards.
- **Markers** (`@pytest.mark.slow`) tag tests; register them in config to avoid typos.

## Code

`calculator.py` is a small pricing module (`apply_discount`, `parse_amount`, a `Cart` class). `conftest.py` provides a `cart` fixture and registers a `slow` marker. `test_calculator.py` uses each technique above once, with a comment on when to prefer it.

## Test naming

Name tests after behaviour: `test_discount_over_100_percent_is_rejected`, not `test_discount_2`.

## Exercises

1. Add a parametrized test for `parse_amount` with five inputs.
2. Use `monkeypatch.setenv` to make the currency symbol configurable.

## Run it

```bash
cd course/03-code-quality
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-pytest-fundamentals
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- pytest (2010)
