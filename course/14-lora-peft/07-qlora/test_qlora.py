import numpy as np
import pytest

from nf4_demo import compare, nf4_levels
from qlora_config import bnb_config, lora_config, weight_memory_gb


def test_nf4_levels() -> None:
    levels = nf4_levels()
    assert levels.shape == (16,)
    assert np.all(np.diff(levels) > 0)
    assert levels[0] == -1.0 and levels[-1] == 1.0
    assert 0.0 in levels


def test_nf4_beats_uniform_int4_on_normal_weights() -> None:
    errs = compare()
    assert errs["nf4"] < errs["int4"]


def test_configs_build_on_cpu() -> None:
    bnb = bnb_config().to_dict()
    assert bnb["load_in_4bit"] and bnb["bnb_4bit_quant_type"] == "nf4"
    assert bnb["bnb_4bit_use_double_quant"]
    assert lora_config().r == 16


def test_memory_estimates() -> None:
    assert weight_memory_gb(7e9, "bf16") == pytest.approx(14.0)
    assert weight_memory_gb(7e9, "nf4") == pytest.approx(3.9375)
    assert weight_memory_gb(7e9, "nf4_double") < weight_memory_gb(7e9, "nf4")
