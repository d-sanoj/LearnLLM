import copy
from pathlib import Path

import pytest

from validate_alerts import budget_consumed, burn_rate, instrumented_metrics, load, validate

DOC = load(Path(__file__).with_name("alerts.yaml"))


def test_real_rules_valid() -> None:
    assert validate(DOC) == []
    names = [r["alert"] for g in DOC["groups"] for r in g["rules"]]
    assert "TriageErrorBudgetFastBurn" in names and len(names) == 5
