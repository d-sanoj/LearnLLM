import pytest

from faithfulness import OverlapJudge, answer_relevance, faithfulness, judge_agreement, split_claims

CONTEXT = "Employees receive 25 days of paid annual leave. Up to five days carry over."


def test_split_claims_drops_citations() -> None:
    assert split_claims("A is true [1]. B is false! C?") == ["A is true .", "B is false!", "C?"]


def test_fully_supported_answer() -> None:
    ans = "Employees receive 25 days of paid annual leave [1]. Five days carry over [1]."
    assert faithfulness(ans, CONTEXT, OverlapJudge()) == 1.0


def test_hallucinated_claim_lowers_faithfulness() -> None:
    ans = "Employees receive 25 days of paid annual leave. Leave requests need CEO approval."
    assert faithfulness(ans, CONTEXT, OverlapJudge()) == pytest.approx(0.5)


def test_answer_relevance() -> None:
    q = "How many days of annual leave do employees receive?"
    assert answer_relevance(q, "Employees receive 25 days of annual leave.") == 1.0
    assert answer_relevance(q, "The canteen opens at noon.") == 0.0


def test_judge_agreement_with_humans() -> None:
    labelled = [
        ("Employees receive 25 days.", CONTEXT, True),
        ("Five days carry over.", CONTEXT, True),
        ("Leave needs CEO approval.", CONTEXT, False),
        ("Employees receive five days of paid annual leave.", CONTEXT, False),
    ]
    assert judge_agreement(OverlapJudge(), labelled) == 0.75
