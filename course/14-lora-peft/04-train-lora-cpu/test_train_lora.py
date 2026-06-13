import pytest

from train_lora import MODEL, PAIRS


def cached() -> bool:
    from huggingface_hub import try_to_load_from_cache

    return isinstance(try_to_load_from_cache(MODEL, "config.json"), str)


def test_pairs() -> None:
    assert len(PAIRS) == 8


@pytest.mark.skipif(not cached(), reason="SmolLM2 not in local HF cache")
def test_masking_and_training() -> None:
    from transformers import AutoTokenizer

    from train_lora import build_batch, train

    tok = AutoTokenizer.from_pretrained(MODEL)
    batch = build_batch(tok, PAIRS[:2])
    assert batch["input_ids"].shape == batch["labels"].shape
    assert (batch["labels"][0] == -100).sum() > 0

    losses, before, after, model = train(steps=12)
    assert losses[-1] < losses[0] / 3
    assert not before.startswith("Ahoy")
    assert after.startswith("Ahoy")
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in model.parameters())
    assert trainable / total < 0.1
