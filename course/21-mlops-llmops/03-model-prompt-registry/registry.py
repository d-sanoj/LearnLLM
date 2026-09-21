"""A prompt registry with stages, approval gates, rollback and audit; plus MLflow aliases for models."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path
from typing import Any

STAGES = ("dev", "staging", "production")
GATES = {"staging": {"accuracy": 0.80}, "production": {"accuracy": 0.85, "groundedness": 0.85}}


class GateFailed(RuntimeError):
    pass


class PromptRegistry:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.data: dict[str, Any] = (
            json.loads(path.read_text())
            if path.exists()
            else {"versions": {}, "stage": {}, "history": {}, "audit": []}
        )

    def _save(self) -> None:
        self.path.write_text(json.dumps(self.data, indent=2, sort_keys=True))

    def _log(self, actor: str, action: str, **details: Any) -> None:
        now = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
        self.data["audit"].append({"at": now, "actor": actor, "action": action, **details})

    def register(self, name: str, template: str, config: dict[str, Any], actor: str) -> int:
        versions = self.data["versions"].setdefault(name, [])
        digest = hashlib.sha256(
            json.dumps([template, config], sort_keys=True).encode()
        ).hexdigest()[:12]
        for v in versions:
            if v["digest"] == digest:
                return int(v["version"])  # identical content: same version
        version = len(versions) + 1
        versions.append(
            {
                "version": version,
                "template": template,
                "config": config,
                "digest": digest,
                "evals": {},
            }
        )
        self._log(actor, "register", name=name, version=version)
        self._save()
        return version

    def get(self, name: str, version: int) -> dict[str, Any]:
        result: dict[str, Any] = self.data["versions"][name][version - 1]
        return result

    def record_eval(self, name: str, version: int, scores: dict[str, float]) -> None:
        self.get(name, version)["evals"].update(scores)
        self._save()

    def current(self, name: str, stage: str) -> int | None:
        return self.data["stage"].get(name, {}).get(stage)

    def promote(
        self, name: str, version: int, stage: str, actor: str, approver: str | None = None
    ) -> None:
        if stage not in STAGES[1:]:
            raise ValueError(f"unknown stage {stage}")
        evals = self.get(name, version)["evals"]
        for metric, minimum in GATES[stage].items():
            if evals.get(metric, 0.0) < minimum:
                raise GateFailed(f"{metric} {evals.get(metric)} below {minimum} for {stage}")
        if stage == "production":
            if not approver or approver == actor:
                raise GateFailed("production needs an approver other than the actor")
            live = self.current(name, "production")
            if live is not None:
                live_evals = self.get(name, live)["evals"]
                worse = [m for m in GATES[stage] if evals[m] < live_evals.get(m, 0.0)]
                if worse:
                    raise GateFailed(f"regression versus production v{live}: {worse}")
        self.data["history"].setdefault(name, {}).setdefault(stage, []).append(version)
        self.data["stage"].setdefault(name, {})[stage] = version
        self._log(actor, "promote", name=name, version=version, stage=stage, approver=approver)
        self._save()

    def rollback(self, name: str, stage: str, actor: str) -> int:
        history = self.data["history"][name][stage]
        if len(history) < 2:
            raise RuntimeError("nothing to roll back to")
        history.pop()
        self.data["stage"][name][stage] = history[-1]
        self._log(actor, "rollback", name=name, stage=stage, version=history[-1])
        self._save()
        return int(history[-1])


def mlflow_champion_flow(
    tracking_uri: str, artifacts: Path, model_name: str = "triage-classifier"
) -> dict[str, str]:
    """Register two model versions and move the 'champion' alias, as MLflow recommends instead of stages."""
    import mlflow
    from mlflow.tracking import MlflowClient

    mlflow.set_tracking_uri(tracking_uri)
    client = MlflowClient()
    client.create_registered_model(model_name)
    versions = []
    for name in ("model-a", "model-b"):
        folder = artifacts / name  # in real use: the artifact folder of a training run
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "MLmodel").write_text(f"name: {name}\n")
        mv = client.create_model_version(model_name, source=folder.as_uri(), run_id=None)
        versions.append(mv.version)
    client.set_registered_model_alias(model_name, "champion", versions[0])
    client.set_registered_model_alias(model_name, "challenger", versions[1])
    client.set_registered_model_alias(model_name, "champion", versions[1])  # promote the challenger
    champ = client.get_model_version_by_alias(model_name, "champion")
    return {"champion": str(champ.version), "versions": ",".join(map(str, versions))}
