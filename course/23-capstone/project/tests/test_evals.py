import pytest

from evals.run_evals import THRESHOLDS, evaluate, load, main
from support_platform.app import build_container


def test_golden_set_shape() -> None:
    items = load()
    assert len(items) >= 15 and len({i["id"] for i in items}) == len(items)
    assert sum(i["source"] is None for i in items) >= 3


def test_gate_passes_on_current_pipeline(capsys: pytest.CaptureFixture[str]) -> None:
    assert main() == 0
    assert '"passed": true' in capsys.readouterr().out


def test_gate_fails_when_quality_drops() -> None:
    qa = build_container().qa
    qa.threshold = 0.99  # sabotage: refuse everything
    report = evaluate(qa, load())
    assert not report["passed"]
    assert report["metrics"]["citation_accuracy"] < THRESHOLDS["citation_accuracy"]
