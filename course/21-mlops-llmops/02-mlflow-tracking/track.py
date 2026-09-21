"""Track a small prompt-configuration grid search with MLflow, fully local."""

from __future__ import annotations

import itertools
from pathlib import Path
from typing import Any

import mlflow
from mlflow.tracking import MlflowClient

PROMPTS = {
    "v1": "Classify the ticket.",
    "v2": "Classify the ticket into billing, bug, account, how_to or other. Reply with JSON.",
}


def score(prompt_version: str, temperature: float, k: int) -> float:
    """Deterministic stand-in for an evaluation run."""
    base = 0.70 if prompt_version == "v1" else 0.82
    return round(base - 0.1 * temperature + 0.01 * min(k, 5), 3)


def setup(root: Path, experiment: str = "triage-prompts") -> str:
    root.mkdir(parents=True, exist_ok=True)
    mlflow.set_tracking_uri(f"sqlite:///{root / 'mlflow.db'}")
    exp = mlflow.get_experiment_by_name(experiment)
    if exp is None:
        return mlflow.create_experiment(experiment, artifact_location=(root / "artifacts").as_uri())
    return exp.experiment_id


def run_grid(root: Path) -> list[str]:
    exp_id = setup(root)
    run_ids = []
    for version, temp, k in itertools.product(PROMPTS, (0.0, 0.7), (3, 8)):
        with mlflow.start_run(experiment_id=exp_id, run_name=f"{version}-t{temp}-k{k}") as run:
            mlflow.log_params({"prompt_version": version, "temperature": temp, "k": k})
            mlflow.set_tag("task", "triage")
            for step in range(3):  # e.g. three evaluation batches
                mlflow.log_metric(
                    "accuracy", round(score(version, temp, k) - 0.02 * (2 - step), 3), step=step
                )
            mlflow.log_metric("cost_per_ticket_usd", 0.0004 * k)
            mlflow.log_text(PROMPTS[version], "prompt.txt")
            mlflow.log_dict({"version": version, "temperature": temp, "k": k}, "config.json")
            run_ids.append(run.info.run_id)
    return run_ids


def best_run(root: Path, metric: str = "accuracy") -> dict[str, Any]:
    exp_id = setup(root)
    runs = MlflowClient().search_runs([exp_id], order_by=[f"metrics.{metric} DESC"], max_results=1)
    r = runs[0]
    return {"run_id": r.info.run_id, "params": r.data.params, metric: r.data.metrics[metric]}


if __name__ == "__main__":
    here = Path("mlruns-demo")
    run_grid(here)
    print(best_run(here))
