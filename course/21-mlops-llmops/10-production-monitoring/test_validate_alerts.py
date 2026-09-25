import copy
from pathlib import Path

import pytest

from validate_alerts import budget_consumed, burn_rate, instrumented_metrics, load, validate

DOC = load(Path(__file__).with_name("alerts.yaml"))


def test_real_rules_valid() -> None:
    assert validate(DOC) == []
    names = [r["alert"] for g in DOC["groups"] for r in g["rules"]]
    assert "TriageErrorBudgetFastBurn" in names and len(names) == 5


def test_broken_rules() -> None:
    bad = copy.deepcopy(DOC)
    r = bad["groups"][0]["rules"][0]
    r["for"] = "two minutes"
    r["labels"]["severity"] = "critical"
    r["annotations"]["runbook_url"] = ""
    r["expr"] = r["expr"].replace("[5m]", "[1h]").replace("0.001", "0.01")
    bad["groups"][1]["rules"].append(copy.deepcopy(bad["groups"][1]["rules"][0]))
    errors = "\n".join(validate(bad))
    for expected in (
        "duration",
        "severity",
        "runbook_url",
        "long and a short window",
        "SLO budget 0.001",
        "duplicate",
    ):
        assert expected in errors


def test_burn_rate_math() -> None:
    assert burn_rate(0.0144, 99.9) == 14.4
    assert budget_consumed(14.4, 1) == 0.02
    assert budget_consumed(6, 6) == pytest.approx(0.05)


def test_instrumentation_export() -> None:
    text = instrumented_metrics([200, 200, 500], [0.3, 1.5, 3.0])
    assert 'triage_requests_total{status="200"} 2.0' in text
    assert 'triage_ttft_seconds_bucket{le="2.0"} 2.0' in text
    assert "triage_ttft_seconds_count 3.0" in text
