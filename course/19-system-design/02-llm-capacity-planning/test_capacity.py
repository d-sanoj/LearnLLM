import pytest

from capacity import (
    api_cost_per_month,
    break_even_tokens_per_month,
    concurrency,
    replicas_needed,
    request_seconds,
    self_hosted_cost_per_m_tokens,
)


def test_littles_law_example() -> None:
    w = request_seconds(ttft_s=0.5, output_tokens=275, decode_tps=50)
    assert w == pytest.approx(6.0)
    assert concurrency(20, w) == pytest.approx(120)


def test_replicas() -> None:
    assert replicas_needed(peak_output_tps=6000, per_replica_tps=2500) == 4
    assert replicas_needed(10, 2500) == 1


def test_api_cost_with_caching() -> None:
    base = api_cost_per_month(100_000, 2000, 300, price_in_per_m=1.0, price_out_per_m=4.0)
    assert base == pytest.approx(9600.0)
    cached = api_cost_per_month(
        100_000, 2000, 300, 1.0, 4.0, cached_share=0.5, cached_price_per_m=0.1
    )
    assert cached == pytest.approx(6900.0)


def test_utilisation_drives_self_hosted_price() -> None:
    busy = self_hosted_cost_per_m_tokens(2.0, replica_tps=2000, utilisation=0.7)
    idle = self_hosted_cost_per_m_tokens(2.0, replica_tps=2000, utilisation=0.2)
    assert idle == pytest.approx(busy * 3.5, rel=0.01)
    assert break_even_tokens_per_month(2.0, replicas=2, api_price_per_m=4.0) == pytest.approx(
        1.44e9 / 2
    )
