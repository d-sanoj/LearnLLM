import numpy as np
import pytest

from cfg import guided_sample, sweep


def test_w0_is_unconditional() -> None:
    x = guided_sample(20_000, c=1, w=0.0)
    assert (x > 0).mean() == pytest.approx(0.5, abs=0.03)


def test_w1_matches_conditional_distribution() -> None:
    x = guided_sample(20_000, c=1, w=1.0)
    assert x.mean() == pytest.approx(2.0, abs=0.05)
    assert x.std() == pytest.approx(0.7, abs=0.05)


def test_guidance_trades_diversity_for_adherence() -> None:
    rows = sweep()
    acc = [r["accuracy"] for r in rows]
    div = [r["diversity"] for r in rows[1:]]
    assert acc[0] < acc[1] <= acc[-1]
    assert acc[-1] > 0.999
    assert np.all(np.diff(div) < 0)
