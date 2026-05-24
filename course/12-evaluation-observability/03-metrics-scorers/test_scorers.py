import pytest

from scorers import Criterion, embedding_similarity, exact_match, normalize, rubric_score, token_f1


def test_normalize() -> None:
    assert normalize("The  Eiffel Tower!") == "eiffel tower"


def test_exact_match_ignores_articles_and_punctuation() -> None:
    assert exact_match("The Eiffel Tower.", "eiffel tower") == 1.0
    assert exact_match("Eiffel", "eiffel tower") == 0.0


def test_token_f1_partial_credit() -> None:
    assert token_f1("Paris France", "Paris") == pytest.approx(2 * 0.5 * 1 / 1.5)
    assert token_f1("", "") == 1.0
    assert token_f1("x", "y") == 0.0


def test_negation_fools_overlap_metrics() -> None:
    ref = "refunds are allowed"
    wrong = "refunds are not allowed"
    assert token_f1(wrong, ref) > 0.8
    assert embedding_similarity(wrong, ref) > 0.8


def test_rubric_partial_credit() -> None:
    rubric = [
        Criterion("mentions 30 days", 2, lambda a: "30 days" in a),
        Criterion("polite", 1, lambda a: "please" in a.lower()),
        Criterion("short", 1, lambda a: len(a) < 80),
    ]
    score, missing = rubric_score("Submit claims within 30 days.", rubric)
    assert score == 0.75
    assert missing == ["polite"]
