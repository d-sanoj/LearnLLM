import numpy as np
import pytest

from compare_models import Autoregressive, data, energy_distance, scores


def test_energy_distance_basics() -> None:
    a = data(300, 0)
    assert energy_distance(a, a) == pytest.approx(0.0, abs=1e-12)
    assert energy_distance(a, a + 3.0) > 1.0


def test_autoregressive_conditional_structure() -> None:
    model = Autoregressive(bins=20).fit(data(2000, 0))
    np.testing.assert_allclose(model.p2_given_1.sum(1), 1.0)
    s = model.sample(500, seed=1)
    assert s.shape == (500, 2)
    assert np.all(s >= model.lo) and np.all(s <= model.hi)


def test_all_models_beat_noise() -> None:
    s = scores()
    for name in ("autoregressive", "mixture", "gan"):
        assert s[name] < s["noise"] / 2, name
