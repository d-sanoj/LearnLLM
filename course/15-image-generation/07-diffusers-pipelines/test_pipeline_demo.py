import numpy as np
import pytest

from pipeline_demo import TINY, generate, optional_sd_turbo, use_scheduler


def cached() -> bool:
    from huggingface_hub import try_to_load_from_cache

    return isinstance(try_to_load_from_cache(TINY, "model_index.json"), str)


needs_tiny = pytest.mark.skipif(not cached(), reason="tiny SD pipeline not in local HF cache")


@pytest.fixture(scope="module")
def pipe():  # type: ignore[no-untyped-def]
    from pipeline_demo import tiny_pipeline

    return tiny_pipeline()


@needs_tiny
def test_scheduler_swap(pipe) -> None:  # type: ignore[no-untyped-def]
    for name in ("DDIMScheduler", "EulerDiscreteScheduler"):
        assert type(use_scheduler(pipe, name).scheduler).__name__ == name
        assert generate(pipe, "a boat", seed=0).shape == (1, 64, 64, 3)


@needs_tiny
def test_seeds(pipe) -> None:  # type: ignore[no-untyped-def]
    use_scheduler(pipe, "DDIMScheduler")
    a, b, c = (generate(pipe, "a boat", seed=s) for s in (1, 1, 2))
    np.testing.assert_allclose(a, b)
    assert not np.allclose(a, c)
    assert generate(pipe, "a boat", seed=1, n=3).shape[0] == 3


def test_turbo_requires_opt_in(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("RUN_SD_TURBO", raising=False)
    with pytest.raises(RuntimeError, match="RUN_SD_TURBO"):
        optional_sd_turbo("x")
