from pathlib import Path

import pytest

from registry import GateFailed, PromptRegistry, mlflow_champion_flow

CFG = {"model": "small-model-2026-08", "temperature": 0.0}


def setup(tmp_path: Path) -> PromptRegistry:
    reg = PromptRegistry(tmp_path / "registry.json")
    v1 = reg.register("triage", "Classify: {ticket}", CFG, actor="ana")
    reg.record_eval("triage", v1, {"accuracy": 0.86, "groundedness": 0.88})
    reg.promote("triage", v1, "staging", actor="ana")
    reg.promote("triage", v1, "production", actor="ana", approver="ben")
    return reg


def test_versions_are_immutable_and_deduplicated(tmp_path: Path) -> None:
    reg = setup(tmp_path)
    assert reg.register("triage", "Classify: {ticket}", CFG, actor="ana") == 1
    assert reg.register("triage", "Classify as JSON: {ticket}", CFG, actor="ana") == 2
    assert (
        PromptRegistry(tmp_path / "registry.json")
        .get("triage", 2)["template"]
        .startswith("Classify as JSON")
    )


def test_gates(tmp_path: Path) -> None:
    reg = setup(tmp_path)
    v2 = reg.register("triage", "v2 {ticket}", CFG, actor="ana")
    reg.record_eval("triage", v2, {"accuracy": 0.79})
    with pytest.raises(GateFailed, match="accuracy"):
        reg.promote("triage", v2, "staging", actor="ana")
    reg.record_eval("triage", v2, {"accuracy": 0.90, "groundedness": 0.86})
    reg.promote("triage", v2, "staging", actor="ana")
    with pytest.raises(GateFailed, match="approver"):
        reg.promote("triage", v2, "production", actor="ana", approver="ana")
    with pytest.raises(GateFailed, match="regression"):
        reg.promote(
            "triage", v2, "production", actor="ana", approver="ben"
        )  # groundedness 0.86 < 0.88


def test_rollback_and_audit(tmp_path: Path) -> None:
    reg = setup(tmp_path)
    v2 = reg.register("triage", "v2 {ticket}", CFG, actor="ana")
    reg.record_eval("triage", v2, {"accuracy": 0.9, "groundedness": 0.9})
    reg.promote("triage", v2, "production", actor="ana", approver="ben")
    assert reg.current("triage", "production") == 2
    assert reg.rollback("triage", "production", actor="ops") == 1
    actions = [(a["action"], a.get("version")) for a in reg.data["audit"]]
    assert actions[-1] == ("rollback", 1) and ("promote", 2) in actions


def test_mlflow_aliases(tmp_path: Path) -> None:
    result = mlflow_champion_flow(f"sqlite:///{tmp_path / 'mlflow.db'}", tmp_path / "models")
    assert result == {"champion": "2", "versions": "1,2"}
