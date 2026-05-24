# Eval gating in CI

Module 12 · Evaluation & Observability · lesson 5 of 8

**Goal.** Thresholds, baselines, snapshot comparison and a fail-the-build script.

## Make quality a build failure

An eval that nobody runs protects nothing. Gate merges on it:

1. Run the harness in CI on every pull request that touches prompts, models, retrieval or tools.
2. Compare against a **baseline** stored in the repository (the last accepted results).
3. Fail the build when:
   - an **absolute threshold** is missed (pass rate below 0.85, p95 latency above 3 s), or
   - a **regression** exceeds a tolerance compared with the baseline (pass rate dropped by more than 2 points), or
   - a **pinned case** (a critical scenario or a former production bug) fails at all.
4. Print a readable diff: which cases flipped from pass to fail and vice versa.
5. Update the baseline deliberately, in the same pull request, with review.

Non-determinism means small fluctuations are normal: use tolerances, repeat flaky cases, and keep the gate strict only on pinned cases.

## Code

`gate.py` loads a current and a baseline results file (JSON: case ID → pass, plus metrics), applies thresholds, regression tolerances and pinned cases, prints a Markdown summary of flips and exits non-zero on failure (`python gate.py current.json baseline.json`). Tests cover passing runs, threshold failures, regression failures within and beyond tolerance, pinned-case failures and the CLI exit code.

## Exercises

1. Wire `gate.py` into the GitHub Actions workflow from module 03.
2. Post the Markdown summary as a pull-request comment.

## Run it

```bash
cd course/12-evaluation-observability
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-eval-ci-gating
python gate.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Continuous integration (2000s)
