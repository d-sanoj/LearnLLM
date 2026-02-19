import pytest

from model_memory import (
    GIB,
    adam_training_bytes,
    chinchilla_tokens,
    fits,
    gpt_params,
    kv_cache_bytes,
    training_flops,
    weights_bytes,
)


def test_gpt2_small_exact_parameter_count():
    assert gpt_params(12, 768, 50257, 1024) == 124_439_808


def test_weight_memory_by_dtype():
    n = 7_000_000_000
    assert weights_bytes(n, "bf16") == 14e9
    assert weights_bytes(n, "int4") == 3.5e9
    with pytest.raises(ValueError):
        weights_bytes(n, "fp8x")


def test_adam_rule_of_thumb():
    assert adam_training_bytes(1_000_000_000) == 16e9


def test_kv_cache_for_7b_class_model():
    assert kv_cache_bytes(32, 32, 128, 4096) / GIB == pytest.approx(2.0)
    assert kv_cache_bytes(32, 32, 128, 1) == 512 * 1024  # 0.5 MiB per token


def test_chinchilla_budget_and_flops():
    n = 1_000_000_000
    d = chinchilla_tokens(n)
    assert d == 20_000_000_000
    assert training_flops(n, d) == pytest.approx(1.2e20)


def test_fits():
    assert fits(7_000_000_000, "int4", 8)
    assert not fits(7_000_000_000, "fp32", 24)
