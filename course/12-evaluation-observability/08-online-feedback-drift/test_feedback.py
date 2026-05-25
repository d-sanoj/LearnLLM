import numpy as np
import pytest

from feedback import FeedbackStore, centroid_drift, psi, redact, two_proportion_z


def test_redaction() -> None:
    assert (
        redact("mail me at ana.k@example.com or +44 20 7946 0958")
        == "mail me at [email] or [phone]"
    )


def test_summary_by_variant() -> None:
    store = FeedbackStore()
    for i in range(10):
        store.add(f"a{i}", "A", i < 6)
        store.add(f"b{i}", "B", i < 8, comment="contact x@y.io")
    s = store.summary()
    assert s.loc["A", "rate"] == pytest.approx(0.6)
    assert s.loc["B", "rate"] == pytest.approx(0.8)
    assert all("[email]" in str(r["comment"]) for r in store.rows if r["variant"] == "B")


def test_ab_significance() -> None:
    assert two_proportion_z(700, 1000, 760, 1000).significant()
    small = two_proportion_z(7, 10, 8, 10)
    assert not small.significant()
    assert small.p_value > 0.5


def test_drift_metrics() -> None:
    rng = np.random.default_rng(0)
    ref = rng.normal(loc=1.0, size=(500, 8))
    same = rng.normal(loc=1.0, size=(500, 8))
    shifted = rng.normal(loc=1.0, size=(500, 8)) + np.array([3, 0, 0, 0, 0, 0, 0, -1.0])
    assert centroid_drift(ref, same) < 0.01
    assert centroid_drift(ref, shifted) > 0.1
    base = ["billing"] * 50 + ["shipping"] * 50
    assert psi(base, base) == pytest.approx(0.0, abs=1e-9)
    assert psi(base, ["billing"] * 20 + ["shipping"] * 30 + ["returns"] * 50) > 0.25
