import pytest

from memory_math import GB, adapter_storage_mb, full_finetune_bytes, lora_params, peft_bytes


def test_full_finetune_7b() -> None:
    assert full_finetune_bytes(7e9) / GB == pytest.approx(112)


def test_peft_7b_is_much_smaller() -> None:
    trainable = lora_params(hidden=4096, layers=32, rank=16)
    assert trainable == 16_777_216
    assert peft_bytes(7e9, trainable) / GB == pytest.approx(14.27, abs=0.01)


def test_smollm2_sized_adapter() -> None:
    trainable = lora_params(hidden=576, layers=30, rank=8, matrices_per_layer=2)
    assert trainable == 552_960
    assert adapter_storage_mb(trainable) == pytest.approx(1.106, abs=1e-3)
