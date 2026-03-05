import pytest

from fewshot import Example, build_prompt, estimate_tokens, select_examples, similarity

POOL = [
    Example("I forgot my password and cannot log in", "access"),
    Example("Password reset link does not arrive", "access"),
    Example("The printer on floor 3 is jammed", "hardware"),
    Example("My monitor flickers constantly", "hardware"),
    Example("I was charged twice on the invoice", "billing"),
    Example("Need a refund for a duplicate invoice", "billing"),
]


def test_similarity_bounds():
    assert similarity("a b", "a b") == 1.0
    assert similarity("a", "b") == 0.0
    assert similarity("", "") == 0.0


def test_selection_covers_labels_and_puts_best_last():
    chosen = select_examples(POOL, "cannot log in, password expired", k=3)
    assert {e.label for e in chosen} == {"access", "hardware", "billing"}
    assert chosen[-1].label == "access"


def test_selection_fills_by_similarity_after_coverage():
    chosen = select_examples(POOL, "password reset problem", k=4)
    assert sum(e.label == "access" for e in chosen) == 2


def test_prompt_respects_budget_and_ends_with_query():
    prompt = build_prompt(POOL, "printer jammed again", k=6, max_tokens=120)
    assert estimate_tokens(prompt) <= 120
    assert prompt.endswith("### Ticket\nprinter jammed again\n### Label\n")
    assert "access, billing, hardware" in prompt


def test_budget_too_small():
    with pytest.raises(ValueError):
        build_prompt(POOL, "x", max_tokens=5)
