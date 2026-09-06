import pytest

from estimator import EXAMPLE, LATENCY_MS, Requirements, estimate, latency_budget


def test_worked_example() -> None:
    e = estimate(EXAMPLE)
    assert e["requests_per_day"] == 400_000
    assert e["avg_rps"] == pytest.approx(4.63, abs=0.01)
    assert e["peak_rps"] == pytest.approx(13.89, abs=0.01)
    assert e["peak_output_tps"] == pytest.approx(4167, abs=1)
    assert e["tokens_per_day_millions"] == 720.0
    assert e["storage_gb"] == pytest.approx(1752.0)


def test_scaling_is_linear() -> None:
    small = estimate(Requirements(1_000, 10, 100, 100))
    big = estimate(Requirements(10_000, 10, 100, 100))
    assert big["peak_rps"] == pytest.approx(10 * small["peak_rps"], rel=0.01)


def test_latency_budget() -> None:
    path = [
        ("gateway", LATENCY_MS["dc_round_trip"]),
        ("retrieval", LATENCY_MS["vector_search_1m"]),
        ("db", LATENCY_MS["postgres_indexed_query"]),
        ("llm_first_token", 450.0),
    ]
    b = latency_budget(path, target_ms=800)
    assert b["total_ms"] == 463.5 and b["fits"] == 1.0
    assert latency_budget(path, 400)["headroom_ms"] < 0
