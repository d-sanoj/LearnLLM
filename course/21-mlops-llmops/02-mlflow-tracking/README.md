# Experiment tracking with MLflow

Module 21 · Deployment, MLOps & LLMOps · lesson 2 of 10

**Goal.** Log params, metrics and artifacts to a local file store.

## Remembering every experiment

**MLflow** (open-sourced by Databricks in June 2018) tracks experiments: each **run** records parameters, metrics (with steps), tags and artifacts (files: plots, models, prompt templates, evaluation tables). Runs belong to **experiments**, and the MLflow UI compares them side by side.

Everything here runs locally: the tracking store is a **SQLite file** and artifacts go to a local folder, so no server is needed (`mlflow ui --backend-store-uri sqlite:///mlflow.db` shows them in a browser).

**Version note.** MLflow 3.x (from June 2025) reorganised parts of the API around GenAI tracing and the `LoggedModel` concept. This lesson uses the long-stable tracking calls (`set_experiment`, `start_run`, `log_param(s)`, `log_metric(s)`, `log_text`, `log_dict`, `MlflowClient.search_runs`) with the version pinned in the module lock file.

What to log for LLM work:

- **Params:** model id, prompt version, temperature, retrieval `k`, chunk size.
- **Metrics:** evaluation scores (groundedness, accuracy), latency percentiles, tokens and cost per example.
- **Artifacts:** the exact prompt template, the evaluation table, failure examples.

## Code

`track.py` runs a small grid search over a toy "triage prompt" configuration space with a deterministic scoring function, logs each configuration as an MLflow run with params, per-step metrics and artifacts, then queries the best run by a metric. Tests run it in a temporary directory and check the stored runs, metric history, artifacts and best-run selection.

## Exercises

1. Log the evaluation table from module 12 as an artifact with `mlflow.log_table` and compare two prompt versions.
2. Add a parent run with nested child runs for each grid point.

## Run it

```bash
cd course/21-mlops-llmops
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-mlflow-tracking
python track.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- MLflow (Jun 2018)
- Care: mlflow 3.x (Jun 2025) changed APIs: pin by day.
