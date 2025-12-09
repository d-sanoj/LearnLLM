import pytest

from forecast import percentile_weeks, poker_consensus, simulate_weeks, to_tshirt


def test_poker_consensus():
    assert poker_consensus([3, 5, 5])
    assert not poker_consensus([2, 13])
    with pytest.raises(ValueError):
        poker_consensus([4])


def test_tshirt():
    assert [to_tshirt(p) for p in (1, 3, 8, 13)] == ["S", "M", "L", "XL"]


def test_constant_throughput_is_deterministic():
    sims = simulate_weeks([5], backlog=20, trials=50)
    assert set(sims) == {4}


def test_simulation_is_seeded_and_ordered():
    a = simulate_weeks([3, 5, 2, 4, 6], 40, trials=500, seed=1)
    b = simulate_weeks([3, 5, 2, 4, 6], 40, trials=500, seed=1)
    assert a == b
    assert a == sorted(a)


def test_percentiles_increase_with_confidence():
    sims = simulate_weeks([3, 5, 2, 4, 6], 40, trials=2000)
    assert percentile_weeks(sims, 50) <= percentile_weeks(sims, 85) <= percentile_weeks(sims, 95)
    assert 40 / 6 <= percentile_weeks(sims, 50) <= 40 / 2


def test_invalid_throughput():
    with pytest.raises(ValueError):
        simulate_weeks([0, 0], 5)
