from pathlib import Path

import mlflow
from mlflow.tracking import MlflowClient

from track import best_run, run_grid, setup


def test_grid_is_tracked(tmp_path: Path) -> None:
    ids = run_grid(tmp_path)
    assert len(ids) == 8
    client = MlflowClient()
    run = client.get_run(ids[0])
    assert run.data.params == {"prompt_version": "v1", "temperature": "0.0", "k": "3"}
    assert run.data.tags["task"] == "triage"
    history = client.get_metric_history(ids[0], "accuracy")
    assert [m.step for m in history] == [0, 1, 2]
    artifacts = {a.path for a in client.list_artifacts(ids[0])}
    assert artifacts == {"prompt.txt", "config.json"}
    text = mlflow.artifacts.load_text(f"runs:/{ids[0]}/prompt.txt")
    assert text == "Classify the ticket."


def test_best_run(tmp_path: Path) -> None:
    run_grid(tmp_path)
    best = best_run(tmp_path)
    assert best["params"] == {"prompt_version": "v2", "temperature": "0.0", "k": "8"}
    assert best["accuracy"] == 0.87
    assert setup(tmp_path) == setup(tmp_path)  # experiment reused, not duplicated
