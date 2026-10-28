# CI/CD pipeline

Module 23 · Capstone: AI Support Platform · lesson 18 of 22

**Goal.** Lint, type, test, eval gate and image build steps; validated offline.

## Every commit proves itself

`.github/workflows/capstone-ci.yml` (at the repository root, where GitHub looks for workflows) runs the capstone's quality gate on every pull request and push to `main` that touches `course/23-capstone/`:

1. **check:** set up Python 3.12 with `astral-sh/setup-uv`, install the project with its `dev` extra, and run `make check` (ruff, formatter check, mypy, pytest): the same command developers run locally (lesson 03).
2. **evals:** run `python evals/run_evals.py`; a drop below the golden-set thresholds fails the build (lesson 11).
3. **image:** on pushes to `main` only, after both gates pass, build the Docker image (lesson 17). Publishing to a registry and deploying are left to a separate, protected workflow with environment approvals.

Workflow hygiene from module 17: least-privilege `permissions: contents: read`, `concurrency` to cancel superseded runs, `timeout-minutes` on every job, path filters so unrelated changes do not trigger it, and actions pinned to major versions (pin to commit SHAs for stricter supply-chain control).

The workflow runs on GitHub once pushed; `tests/test_ci_config.py` validates its structure offline so mistakes are caught before pushing.

## Exercises

1. Add a job that runs `alembic upgrade head` against a PostgreSQL service container.
2. Upload the evaluation report as a build artifact and post a summary with `$GITHUB_STEP_SUMMARY`.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- GitHub Actions (2019)
- Care: Workflow runs on GitHub once pushed.
