import math

import pytest

from slo_budget import (
    allowed_downtime_minutes,
    budget_consumed,
    burn_rate,
    latency_slo_met,
    percentile,
)


def test_allowed_downtime_999_over_30_days():
    assert allowed_downtime_minutes(0.999, 30) == pytest.approx(43.2)


def test_invalid_slo():
    with pytest.raises(ValueError):
        allowed_downtime_minutes(1.5, 30)


def test_budget_consumed_and_perfect_slo():
    assert budget_consumed(0.999, 30, 21.6) == pytest.approx(0.5)
    assert budget_consumed(1.0, 30, 0) == 0.0
    assert math.isinf(budget_consumed(1.0, 30, 1))


def test_burn_rate():
    assert burn_rate(0.999, 0.001) == pytest.approx(1.0)
    assert burn_rate(0.999, 0.01) == pytest.approx(10.0)


def test_percentile_nearest_rank():
    data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    assert percentile(data, 50) == 5
    assert percentile(data, 95) == 10
    assert percentile([3.0], 99) == 3.0
    with pytest.raises(ValueError):
        percentile([], 50)


def test_latency_slo():
    assert latency_slo_met([0.4, 0.5, 0.6, 1.9], 75, 1.0)
    assert not latency_slo_met([0.4, 0.5, 0.6, 3.0], 99, 2.0)
