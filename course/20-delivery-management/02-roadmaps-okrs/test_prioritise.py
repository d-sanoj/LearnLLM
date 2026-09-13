import pytest

from prioritise import CANDIDATES, Feature, KeyResult, looks_like_task, okr_score, weighted


def test_rice_order() -> None:
    order = sorted(CANDIDATES, key=lambda f: -f.rice)
    assert [f.name for f in order] == [
        "evaluation gate",
        "streaming answers",
        "fine-tuned classifier",
        "admin page",
    ]
    assert CANDIDATES[1].rice == 1080.0
    with pytest.raises(ValueError):
        _ = Feature("x", 10, impact=5, confidence=0.5, effort=1).rice
