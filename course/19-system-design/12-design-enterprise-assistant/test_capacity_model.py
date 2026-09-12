from pathlib import Path

from capacity_model import Assumptions, model

DOC = (Path(__file__).parent / "design_doc.md").read_text()


def test_numbers_match_design_doc() -> None:
    m = model()
    assert m["questions_per_day"] == 72_000
    assert m["peak_qps"] == 7.5
    assert m["model_qps"] == 5.62
    assert m["concurrency"] == 39.4
    assert m["peak_output_tps"] == 1688
    assert m["api_cost_month"] == 2398
    assert m["cost_per_question"] == 0.0011
    assert m["replicas"] == 2
    assert m["index_gb"] == 9.2
    for text in ("72,000", "7.5", "5.62", "39.4", "1,688", "$2,398", "$0.0011", "9.2 GB"):
        assert text in DOC


def test_cache_hit_rate_reduces_load_and_cost() -> None:
    base, better = model(), model(Assumptions(cache_hit_rate=0.5))
    assert better["model_qps"] < base["model_qps"]
    assert better["api_cost_month"] < base["api_cost_month"]


def test_ten_x_scale() -> None:
    big = model(Assumptions(employees=300_000))
    assert big["peak_qps"] == 75.0
    assert big["replicas"] > model()["replicas"]
