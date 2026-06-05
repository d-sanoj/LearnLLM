import pytest

from classifier import BASE, HELD_OUT, TRAIN


def cached() -> bool:
    from huggingface_hub import try_to_load_from_cache

    return isinstance(try_to_load_from_cache(BASE, "config.json"), str)


def test_data_is_balanced_and_disjoint() -> None:
    assert sum(y for _, y in TRAIN) == len(TRAIN) // 2
    assert not {t for t, _ in TRAIN} & {t for t, _ in HELD_OUT}


@pytest.mark.skipif(not cached(), reason="base encoder not in local HF cache")
def test_fine_tuning_improves_held_out_accuracy() -> None:
    from classifier import fine_tune

    result = fine_tune()
    assert result["train"] == 1.0
    assert result["after"] >= 0.875
    assert result["after"] > result["before"]
