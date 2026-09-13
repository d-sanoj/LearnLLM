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


def test_weighted_scoring() -> None:
    w = {"value": 0.5, "risk_reduction": 0.3, "cost": 0.2}
    ranked = weighted(
        {
            "eval gate": {"value": 4, "risk_reduction": 5, "cost": 3},
            "admin page": {"value": 2, "risk_reduction": 1, "cost": 4},
        },
        w,
    )
    assert ranked == [("eval gate", 4.1), ("admin page", 2.1)]
    with pytest.raises(ValueError):
        weighted({}, {"value": 0.5})


def test_okr_scoring() -> None:
    krs = [
        KeyResult("Groundedness from 70% to 85% on the eval set", 70, 85, 82),
        KeyResult("p95 latency from 6 s to 3 s", 6, 3, 4.5),
        KeyResult("Cost per answer from $0.02 to $0.01", 0.02, 0.01, 0.025),
    ]
    assert [k.progress for k in krs] == [0.8, 0.5, 0.0]
    assert okr_score(krs) == 0.43
    assert looks_like_task("Build an evaluation set") and not looks_like_task(krs[0].text)
