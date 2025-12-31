# Test design, fakes and coverage

Module 03 · Code Quality & Enterprise Project Structure · lesson 6 of 10

**Goal.** Unit vs integration, test doubles, fakes over mocks, coverage reports and thresholds.

## Designing tests that earn their keep

The **test pyramid** (Mike Cohn, *Succeeding with Agile*, 2009) recommends many fast unit tests, fewer integration tests and very few end-to-end tests. Slow, broad tests catch wiring bugs; fast, narrow tests catch logic bugs and pinpoint them.

## Test doubles

A **test double** replaces a real dependency. Gerard Meszaros named the kinds in *xUnit Test Patterns* (2007):

- **Dummy**: passed but never used.
- **Stub**: returns canned answers.
- **Spy / mock**: records or verifies calls.
- **Fake**: a working lightweight implementation (an in-memory repository).

Prefer **fakes** for your own ports: they test behaviour (the message was delivered) rather than implementation (method X was called once). Use mocks sparingly, for effects you cannot observe otherwise.

## Coverage

**Coverage** shows which lines or branches your tests executed. It finds *untested* code but cannot prove tested code is *correct*. Use **branch coverage** and a modest threshold as a floor, not a goal; 100% with weak assertions is worse than 85% with strong ones.

## Code

`notifier.py` sends alerts through a `Channel` port with retry and a fallback channel. `test_notifier.py` uses a `FakeChannel` that can fail on demand, tests each branch, and includes a test that runs `pytest --cov` with `--cov-branch` over the module and requires 100% (in a subprocess, skipped when invoked from itself).

## Exercises

1. Add a "quiet hours" rule and write its test first.
2. Find a branch the current tests miss by temporarily deleting a test.

## Run it

```bash
cd course/03-code-quality
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-test-design-coverage
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Test pyramid (Cohn, 2009)
