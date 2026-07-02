import numpy as np
import pytest

from forward_process import alpha_bar, cosine_betas, digits, linear_betas, q_sample, q_step, snr


def test_digits_scaled() -> None:
    x = digits()
    assert x.shape[1:] == (8, 8)
    assert x.min() == -1.0 and x.max() == 1.0


def test_closed_form_matches_iterated_steps() -> None:
    betas = linear_betas(200)
    rng = np.random.default_rng(0)
    x0 = np.full(20_000, 0.7)
    t = 99
    direct = q_sample(x0, t, betas, rng)
    x = x0.copy()
    for s in range(t + 1):
        x = q_step(x, s, betas, rng)
    ab = alpha_bar(betas)[t]
    for sample in (direct, x):
        assert sample.mean() == pytest.approx(np.sqrt(ab) * 0.7, abs=0.02)
        assert sample.var() == pytest.approx(1 - ab, abs=0.02)


@pytest.mark.parametrize("schedule", [linear_betas, cosine_betas])
def test_signal_vanishes_and_snr_monotonic(schedule) -> None:  # type: ignore[no-untyped-def]
    betas = schedule(1000)
    ab = alpha_bar(betas)
    assert ab[0] > 0.99 and ab[-1] < 1e-3
    assert np.all(np.diff(snr(betas)) < 0)


def test_cosine_keeps_more_signal_midway() -> None:
    assert alpha_bar(cosine_betas())[500] > alpha_bar(linear_betas())[500]
