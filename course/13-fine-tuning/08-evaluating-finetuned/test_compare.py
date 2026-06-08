import pytest

from compare import paired, probe_deltas, ship_decision, sign_test


def test_paired_counts() -> None:
    p = paired({"a": 0.5, "b": 0.5, "c": 1.0}, {"a": 1.0, "b": 0.0, "c": 1.0})
    assert (p.wins, p.losses, p.ties) == (1, 1, 1)
    assert p.mean_delta == pytest.approx(0.0)


def test_sign_test_values() -> None:
    assert sign_test(10, 0) == pytest.approx(2 / 1024)
    assert sign_test(6, 4) == pytest.approx(0.7539, abs=1e-4)
    assert sign_test(0, 0) == 1.0


def test_clear_win_ships() -> None:
    base = {f"c{i}": 0.4 for i in range(20)}
    tuned = {f"c{i}": 0.4 if i < 3 else 0.9 for i in range(20)}
    decision = ship_decision(paired(base, tuned), probes={"general": 0.0, "safety": 0.01})
    assert decision.ship and decision.reasons == []


def test_small_noisy_win_does_not_ship() -> None:
    base = {f"c{i}": 0.5 for i in range(8)}
    tuned = {f"c{i}": 1.0 if i < 5 else 0.3 for i in range(8)}
    decision = ship_decision(paired(base, tuned), probes={})
    assert not decision.ship
    assert any("not significant" in r for r in decision.reasons)


def test_probe_regression_blocks() -> None:
    base = {f"c{i}": 0.0 for i in range(12)}
    tuned = {f"c{i}": 1.0 for i in range(12)}
    probes = probe_deltas(
        {"p1": 1.0, "p2": 1.0}, {"p1": 0.8, "p2": 1.0}, {"p1": "safety", "p2": "general"}
    )
    assert probes == {"general": 0.0, "safety": pytest.approx(-0.2)}
    decision = ship_decision(paired(base, tuned), probes)
    assert not decision.ship and decision.reasons == ["probe 'safety' dropped 0.200"]
