import json
from pathlib import Path

import pytest

from gate import GateConfig, check, main

BASE = {"cases": {f"c{i}": True for i in range(20)} | {"c20": False}, "pinned": ["c0"]}


def current(fails: list[str], p95: float = 1.0) -> dict[str, object]:
    cases = {c: c not in fails for c in BASE["cases"]}  # type: ignore[attr-defined]
    return {"cases": cases, "metrics": {"latency_p95_s": p95}}


def test_passes_when_nothing_changes() -> None:
    r = check(current(["c20"]), BASE, GateConfig())
    assert r.ok and r.reasons == []


def test_small_fluctuation_within_tolerance() -> None:
    r = check(current(["c20", "c5"]), BASE, GateConfig(max_regression=0.05))
    assert r.ok
    assert r.newly_failing == ["c5"]


def test_regression_beyond_tolerance() -> None:
    r = check(current(["c20", "c5", "c6"]), BASE, GateConfig(max_regression=0.05))
    assert not r.ok
    assert any("regressed" in x for x in r.reasons)


def test_threshold_latency_and_pinned() -> None:
    r = check(current(["c0", "c20"], p95=4.2), BASE, GateConfig(pinned={"c0"}))
    assert "pinned case c0 failed" in r.reasons
    assert any("latency" in x for x in r.reasons)
    low = check(current([f"c{i}" for i in range(5)]), BASE, GateConfig())
    assert any("below threshold" in x for x in low.reasons)


def test_newly_passing_reported() -> None:
    r = check(current([]), BASE, GateConfig())
    assert r.newly_passing == ["c20"]
    assert "Newly passing: c20" in r.markdown()


@pytest.mark.parametrize(("fails", "code"), [(["c20"], 0), (["c0", "c20"], 1)])
def test_cli_exit_code(tmp_path: Path, fails: list[str], code: int) -> None:
    (tmp_path / "cur.json").write_text(json.dumps(current(fails)))
    (tmp_path / "base.json").write_text(json.dumps(BASE))
    assert main([str(tmp_path / "cur.json"), str(tmp_path / "base.json")]) == code
