import copy
from pathlib import Path

import pytest

from validate_catalog import error_budget_minutes, load, validate

CATALOG = load(Path(__file__).with_name("service_catalog.yaml"))


def test_real_catalog_is_valid() -> None:
    assert validate(CATALOG) == []


@pytest.mark.parametrize(("pct", "minutes"), [(99.9, 43.2), (99.5, 216.0), (99.95, 21.6)])
def test_error_budget(pct: float, minutes: float) -> None:
    assert error_budget_minutes(pct) == minutes


def test_broken_catalog() -> None:
    bad = copy.deepcopy(CATALOG)
    bad["services"]["tickets"]["owner"] = "nobody"
    bad["services"]["tickets"]["depends_on"] = ["gateway", "ghost"]
    del bad["services"]["triage"]["slo"]["latency_p95_ms"]
    bad["services"]["gateway"]["slo"]["availability"] = 100
    errors = "\n".join(validate(bad))
    assert "unknown owner 'nobody'" in errors
    assert "unknown dependency 'ghost'" in errors
    assert "triage: http service needs latency_p95_ms" in errors
    assert "gateway: availability SLO" in errors
    assert "dependency cycle" in errors
