import pytest

from decision_matrix import SCENARIOS, decide


def test_small_team_gets_monolith_family() -> None:
    r = decide(SCENARIOS["startup-3-devs"])
    assert r.choice in {"monolith", "modular_monolith"}
    assert "low_ops_maturity" in r.top_drivers or "simplicity" in r.top_drivers


def test_many_teams_and_gpu_scaling_get_services() -> None:
    r = decide(SCENARIOS["scale-up-6-teams-gpu"])
    assert r.choice == "microservices"
    assert r.top_drivers[0] in {"team_autonomy", "scaling_divergence"}


def test_change_isolation_alone_prefers_modular_monolith_over_monolith() -> None:
    r = decide({"change_isolation": 1, "simplicity": 1})
    assert r.choice == "modular_monolith"


def test_unknown_driver_rejected() -> None:
    with pytest.raises(KeyError):
        decide({"vibes": 1})
