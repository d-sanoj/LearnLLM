import torch

from peft_lora import counts, expected_qv, tiny_llama, with_lora


def test_trainable_count_matches_formula() -> None:
    model = with_lora(tiny_llama(), ["q_proj", "v_proj"], r=8)
    trainable, total = counts(model)
    assert trainable == expected_qv(8)
    assert trainable / total < 0.05


def test_base_frozen_and_output_unchanged() -> None:
    base = tiny_llama()
    ids = torch.randint(0, 256, (1, 10))
    with torch.no_grad():
        before = base(ids).logits.clone()
    peft_model = with_lora(base, ["q_proj", "v_proj"])
    frozen = [n for n, p in peft_model.named_parameters() if "lora_" not in n]
    assert all(not dict(peft_model.named_parameters())[n].requires_grad for n in frozen)
    with torch.no_grad():
        torch.testing.assert_close(peft_model(ids).logits, before)


def test_all_linear_adapts_more() -> None:
    qv, _ = counts(with_lora(tiny_llama(), ["q_proj", "v_proj"]))
    all_linear, _ = counts(with_lora(tiny_llama(), "all-linear"))
    assert all_linear > 3 * qv
