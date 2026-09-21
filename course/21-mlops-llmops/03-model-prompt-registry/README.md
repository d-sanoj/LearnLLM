# Model and prompt registry

Module 21 · Deployment, MLOps & LLMOps · lesson 3 of 10

**Goal.** Version models and prompts with stages and approval gates.

## Which version is in production?

A **registry** answers that question for every deployable artifact. The **MLflow Model Registry** (introduced in 2019) gives registered models numbered versions; current MLflow recommends **aliases** (`@champion`, `@challenger`) and tags over the older fixed stages (`Staging`, `Production`), which were deprecated in MLflow 2.9.

For LLM applications the deployable unit is usually **a prompt plus its configuration** (model id, temperature, output schema, retrieval settings). It needs the same discipline as a model:

- Immutable, numbered versions; never edit a released version.
- **Promotion through environments** (dev → staging → production) with **approval gates**: evaluation scores above thresholds, a human approval for production, and no regression against the current production version.
- One-step **rollback** to the previous production version.
- An audit trail: who promoted what, when, with which evaluation evidence.

## Code

`registry.py` implements a prompt registry stored as JSON: register immutable versions (content hash), attach evaluation results, promote through stages with gates (minimum scores, required approver for production, no regression), roll back, and keep an audit log. It also shows the MLflow equivalent for models: registering versions and moving a `champion` alias with `MlflowClient`. Tests cover the gates, immutability, rollback and the MLflow alias flow against a local SQLite store.

## Exercises

1. Add an expiry: a staging version that has not been promoted in 14 days is archived.
2. Store the registry in the MLflow tracking store as tags instead of a JSON file.

## Run it

```bash
cd course/21-mlops-llmops
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-model-prompt-registry
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- MLflow Model Registry (2019)
