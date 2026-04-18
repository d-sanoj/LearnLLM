import pytest

from rerank import MODEL, KeywordReranker, first_stage, two_stage

DOCS = [
    "An order page has a cancel button, but refunds are handled by email.",
    "To cancel an order, open the order page and click cancel order within 24 hours.",
    "Order history: see an order and its cancel status.",
    "Gift cards cannot be refunded.",
]
QUERY = "cancel an order"


def model_cached() -> bool:
    from huggingface_hub import try_to_load_from_cache

    return isinstance(try_to_load_from_cache(MODEL, "config.json"), str)


def test_first_stage_puts_the_answer_low() -> None:
    assert first_stage(QUERY, DOCS)[0] != 1


def test_rerank_moves_answer_to_top() -> None:
    assert two_stage(QUERY, DOCS, KeywordReranker(), top_n=4, k=2)[0] == 1


def test_top_n_limits_candidates() -> None:
    result = two_stage(QUERY, DOCS, KeywordReranker(), top_n=2, k=5)
    assert len(result) == 2


@pytest.mark.skipif(not model_cached(), reason="cross-encoder not in local HF cache")
def test_real_cross_encoder() -> None:
    from rerank import CrossEncoderReranker

    ranked = two_stage(QUERY, DOCS, CrossEncoderReranker(), top_n=4, k=4)
    assert ranked[0] == 1
    assert ranked[-1] == 3
