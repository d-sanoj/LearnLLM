import numpy as np

from samplers import Schedule, ddim_sample, ddpm_sample, moment_error

MU, S, N = 2.0, 0.5, 20_000
SCHED = Schedule()


def test_ddim_eta0_is_deterministic_given_noise() -> None:
    a = ddim_sample(100, SCHED, MU, S, seed=1, steps=20)
    b = ddim_sample(100, SCHED, MU, S, seed=1, steps=20)
    np.testing.assert_array_equal(a, b)


def test_full_samplers_recover_distribution() -> None:
    assert moment_error(ddpm_sample(N, SCHED, MU, S, seed=0), MU, S) < 0.05
    assert moment_error(ddim_sample(N, SCHED, MU, S, seed=0, steps=200), MU, S) < 0.05


def test_ddim_needs_far_fewer_steps() -> None:
    ddim50 = moment_error(ddim_sample(N, SCHED, MU, S, seed=0, steps=50), MU, S)
    ddpm50 = moment_error(ddpm_sample(N, SCHED, MU, S, seed=0, steps=50), MU, S)
    assert ddim50 < 0.05
    assert ddpm50 > 5 * ddim50


def test_eta_one_adds_randomness() -> None:
    a = ddim_sample(100, SCHED, MU, S, seed=1, steps=20, eta=1.0)
    b = ddim_sample(100, SCHED, MU, S, seed=2, steps=20, eta=1.0)
    assert not np.allclose(a, b)
