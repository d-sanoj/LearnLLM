# Enterprise folder structure

Module 03 · Code Quality & Enterprise Project Structure · lesson 2 of 10

**Goal.** Standard repo anatomy (src, tests, docs, scripts, configs, infra); a scaffold generator with tests.

## What a standard repository looks like

There is no single official layout, but enterprise Python services converge on the same anatomy:

```text
service/
  src/<package>/      application code (api, services, domain, adapters)
  tests/              unit/, integration/, e2e/
  docs/               design docs, ADRs, runbooks
  scripts/            developer and CI helpers
  configs/            non-secret configuration per environment
  infra/              Dockerfile, compose files, Kubernetes manifests
  pyproject.toml      metadata and tool configuration
  README.md  Makefile  .gitignore  .env.example
```

Principles behind it:

- **Separate concerns by folder**: code, tests, documentation and infrastructure change for different reasons and are reviewed by different people.
- **Twelve-Factor App** (Heroku, 2011): one codebase, explicit dependencies, config in the environment, logs as streams.
- **Make the right thing easy**: a new engineer should find the entry point, run the tests and read the runbook within minutes.
- Group application code by **feature or layer** consistently; the next module shows layered architecture in detail.

## Code

`scaffold.py` generates this skeleton from a name, with a README stub, `.gitignore` and empty `__init__.py` files, and refuses to overwrite an existing directory. `check_layout()` reports missing required folders, which is the same check a CI job can run on every repository in an organisation.

## Exercises

1. Add an `ADR` starter file under `docs/adr/`.
2. Make `check_layout` accept a list of extra required paths.

## Run it

```bash
cd course/03-code-quality
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-enterprise-folder-structure
python scaffold.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Twelve-Factor App (2011)
