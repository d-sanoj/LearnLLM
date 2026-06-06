import pytest

from sft_train import MODEL, build_rows


def cached() -> bool:
    from huggingface_hub import try_to_load_from_cache

    return isinstance(try_to_load_from_cache(MODEL, "config.json"), str)


def test_rows_are_prompt_completion() -> None:
    rows = build_rows()
    assert len(rows) == 8
    assert rows[0]["prompt"][0]["role"] == "user"
    assert rows[0]["completion"][0]["content"].startswith("Ahoy matey!")


@pytest.mark.skipif(not cached(), reason="SmolLM2 not in local HF cache")
def test_sft_learns_style() -> None:
    from sft_train import train

    losses, before, after = train(steps=24)
    assert losses[-1] < losses[0] / 3
    assert not before.startswith("Ahoy")
    assert after.startswith("Ahoy matey!")
