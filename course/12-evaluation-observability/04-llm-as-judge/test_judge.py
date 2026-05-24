import pydantic
import pytest

from judge import SimulatedJudge, accuracy, cohen_kappa, debiased, parse_verdict, rubric_prompt


def test_prompt_contains_rubric_and_inputs() -> None:
    p = rubric_prompt("q?", "ref", "ans")
    assert "1 to 5" in p and "Reference: ref" in p and "Answer: ans" in p


def test_parse_verdict() -> None:
    v = parse_verdict('Sure! {"reason": "matches the reference", "score": 5}')
    assert v.score == 5
    with pytest.raises(pydantic.ValidationError):
        parse_verdict('{"reason": "x", "score": 9}')


def test_position_bias_and_debiasing() -> None:
    judge = SimulatedJudge({"good": 0.7, "ok": 0.6, "bad": 0.1}, position_bias=0.2)
    assert judge.compare("q", "good", "ok") == "A"
    assert judge.compare("q", "ok", "good") == "A"  # inconsistent: prefers whatever is first
    assert debiased(judge, "q", "good", "ok") == "tie"
    assert debiased(judge, "q", "good", "bad") == "x"
    assert debiased(judge, "q", "bad", "good") == "y"


def test_agreement_metrics() -> None:
    human = ["pass", "pass", "fail", "fail", "pass", "fail"]
    judge = ["pass", "pass", "fail", "pass", "pass", "fail"]
    assert accuracy(human, judge) == pytest.approx(5 / 6)
    assert cohen_kappa(human, judge) == pytest.approx(2 / 3)
    assert cohen_kappa(human, human) == 1.0
