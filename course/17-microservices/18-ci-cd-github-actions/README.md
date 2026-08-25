# CI/CD with GitHub Actions

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 18 of 18

**Goal.** Lint, type-check, test and build pipeline; workflow validated offline.

## A pipeline for every push

**GitHub Actions** (generally available since November 2019) runs workflows defined in `.github/workflows/*.yml`. This lesson adds `course-ci.yml` at the **repository root**, the first workflow in this repository:

1. **Lint** job: `ruff check` over `course/` and `scripts/` with the course rule set (import sorting is checked per lesson locally, because each lesson folder is its own import root).
2. **Changed modules** job: works out which `course/NN-*` folders changed in the push or pull request.
3. **Test** job: a matrix over the changed modules; each creates a virtualenv from that module's `requirements.txt` with `uv`, then runs `scripts/verify_lessons.py --module <module>` (every lesson's tests, twice).

Because this workflow lives in the repository, **it will run on GitHub after you push**, so it is scoped carefully:

- **Path filters:** only changes under `course/`, `scripts/` or the workflow itself trigger it.
- **Only changed modules are tested**, so a README edit in one module does not install PyTorch for all of them. Manual runs (`workflow_dispatch`) take a module name.
- `permissions: contents: read`, `concurrency` cancelling superseded runs, and `timeout-minutes` on every job.
- Actions are pinned to major versions here (`actions/checkout@v4`, `astral-sh/setup-uv@v6`); pinning to full commit SHAs is stricter and recommended for production.
- Models from Hugging Face are not cached on the runner, so lessons that need them skip those tests automatically, as they do on a fresh laptop.

**Build and deploy stages** (building the lesson 16 images, pushing to a registry, deploying) come in module 21; here the pipeline stops at verified code.

## Code

`check_workflow.py` validates the workflow offline: triggers have path filters, permissions are read-only, every job has a timeout, actions are pinned (no `@main`/`@master`), the test job uses a matrix fed by the changed-modules job, and the referenced script exists. Tests run it on the real workflow and on broken copies.

## Exercises

1. Add a scheduled weekly run of all modules (`schedule:` with a cron) with a small matrix concurrency limit.
2. Upload the verify output as an artifact.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 18-ci-cd-github-actions
python check_workflow.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- GitHub Actions (GA Nov 2019)
- Care: A workflow file in the repo will run on GitHub after pushing: scope it by path filters.
