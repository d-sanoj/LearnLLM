import pytest

from risk_register import Plan, Risk, above, load_risks, ranked


def test_score_and_validation():
    assert Risk("x", 3, 4).score == 12
    with pytest.raises(ValueError):
        Risk("bad", 0, 3)


def test_ranked_orders_by_score_then_name():
    risks = [Risk("b", 2, 2), Risk("a", 2, 2), Risk("c", 5, 5)]
    assert [r.name for r in ranked(risks)] == ["c", "a", "b"]


def test_above_threshold():
    risks = [Risk("low", 1, 2), Risk("high", 4, 4)]
    assert [r.name for r in above(risks, 10)] == ["high"]


def test_uncovered_musts():
    plan = Plan(
        requirements={"search": "must", "export": "should", "login": "must"},
        milestones={"M1": ["search"]},
    )
    assert plan.uncovered_musts() == ["login"]


def test_unknown_label_rejected():
    with pytest.raises(ValueError):
        Plan({"x": "maybe"}).uncovered_musts()


def test_load_risks_from_yaml():
    text = """
- {name: provider outage, likelihood: 3, impact: 4, owner: sam}
- {name: cost overrun, likelihood: 4, impact: 3}
"""
    risks = load_risks(text)
    assert [r.score for r in risks] == [12, 12]
    assert risks[0].owner == "sam"
    with pytest.raises(ValueError):
        load_risks("name: not a list")
