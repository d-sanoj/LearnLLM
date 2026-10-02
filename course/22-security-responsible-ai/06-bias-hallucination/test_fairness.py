import numpy as np

from fairness import (
    bootstrap_ci,
    demographic_parity_difference,
    disparate_impact,
    equal_opportunity_difference,
    inconsistent_numbers,
    selection_rates,
    synthetic_escalations,
    ungrounded_claims,
)


def test_metrics_by_hand() -> None:
    group = np.array(["a"] * 4 + ["b"] * 4)
    pred = np.array([1, 1, 1, 0, 1, 0, 0, 0])
    y = np.array([1, 1, 0, 0, 1, 1, 0, 0])
    assert selection_rates(pred, group) == {"a": 0.75, "b": 0.25}
    assert demographic_parity_difference(pred, group) == 0.5
    assert disparate_impact(pred, group) == round(0.25 / 0.75, 4)
    assert equal_opportunity_difference(y, pred, group) == 0.5


def test_detects_injected_bias() -> None:
    y, pred, group = synthetic_escalations(bias=0.25)
    eod = equal_opportunity_difference(y, pred, group)
    low, _high = bootstrap_ci(y, pred, group, n=200)
    assert 0.18 < eod < 0.32 and low > 0.1
    y, pred, group = synthetic_escalations(bias=0.0, seed=1)
    assert equal_opportunity_difference(y, pred, group) < 0.06
    assert disparate_impact(pred, group) > 0.8


def test_hallucination_checks() -> None:
    sources = ["Refunds are issued within 5 business days to the original payment method."]
    answer = "Refunds are issued within 5 business days. You will also receive a 20% discount voucher by post."
    assert ungrounded_claims(answer, sources) == [
        "You will also receive a 20% discount voucher by post."
    ]
    samples = [
        "Refund in 5 days.",
        "Refund in 5 business days.",
        "Refund in 5 days, plus 30 dollars credit.",
    ]
    assert inconsistent_numbers(samples) == {"30"}
