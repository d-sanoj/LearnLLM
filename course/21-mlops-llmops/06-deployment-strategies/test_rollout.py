import pytest

from rollout import Flags, Router, analyse, bucket, simulate

USERS = [f"user-{i}" for i in range(20_000)]


def test_canary_share_and_stickiness() -> None:
    r = Router("v1", canary="v2", canary_percent=5)
    share = sum(r.route(u) == "v2" for u in USERS) / len(USERS)
    assert share == pytest.approx(0.05, abs=0.01)
    assert all(r.route(u) == r.route(u) for u in USERS[:500])
    r.canary_percent = 25
    assert all(r.route(u) == "v2" for u in USERS if bucket(u) < 5)  # early canary users stay on v2


def test_blue_green_and_shadow() -> None:
    r = Router("blue", shadow="green")
    assert r.mirror("u") == "green" and r.route("u") == "blue"
    old = r.switch("green")
    assert old == "blue" and r.route("u") == "green"
    r.switch(old)
    assert r.route("u") == "blue"


def test_flags() -> None:
    f = Flags()
    f.set("streaming", percent=10, tenants_on={"acme"}, tenants_off={"bank"})
    assert f.enabled("streaming", "acme", "anyone")
    assert not any(f.enabled("streaming", "bank", u) for u in USERS[:1000])
    share = sum(f.enabled("streaming", "other", u) for u in USERS) / len(USERS)
    assert share == pytest.approx(0.10, abs=0.01)
    assert not f.enabled("unknown", "acme", "u")


def test_canary_analysis() -> None:
    stable = simulate(5000, 0.01, 0.2, seed=0)
    assert analyse(stable, simulate(100, 0.01, 0.2, seed=1)) == "hold"
    assert analyse(stable, simulate(1000, 0.01, 0.2, seed=2)) == "promote"
    assert analyse(stable, simulate(1000, 0.05, 0.2, seed=3)) == "rollback"
    assert analyse(stable, simulate(1000, 0.01, 0.4, seed=4)) == "rollback"
