import pytest

from risk_register import Plan, Risk, above, load_risks, ranked


def test_score_and_validation():
    assert Risk("x", 3, 4).score == 12
    with pytest.raises(ValueError):
        Risk("bad", 0, 3)


def test_ranked_orders_by_score_then_name():
    risks = [Risk("b", 2, 2), Risk("a", 2, 2), Risk("c", 5, 5)]
    assert [r.name for r in ranked(risks)] == ["c", "a", "b"]
