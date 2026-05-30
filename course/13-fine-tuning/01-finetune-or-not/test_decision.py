from decision import CostModel, Traits, break_even_requests, recommend


def traits(**kw: object) -> Traits:
    base: dict[str, object] = dict(
        needs_fresh_knowledge=False,
        needs_citations=False,
        style_or_format_consistency=False,
        labelled_examples=0,
        prompt_works_well=True,
        high_volume=False,
    )
    base.update(kw)
    return Traits(**base)  # type: ignore[arg-type]


def test_default_is_prompting() -> None:
    assert recommend(traits()) == ["prompting"]


def test_knowledge_needs_rag_not_tuning() -> None:
    assert recommend(traits(needs_fresh_knowledge=True)) == ["prompting", "rag"]


def test_style_problem_with_data_fine_tunes() -> None:
    t = traits(style_or_format_consistency=True, prompt_works_well=False, labelled_examples=500)
    assert recommend(t) == ["prompting", "fine_tune"]
    t2 = traits(style_or_format_consistency=True, prompt_works_well=False, labelled_examples=30)
    assert recommend(t2) == ["prompting", "collect_data_first"]


def test_break_even() -> None:
    c = CostModel(
        training_cost=50.0,
        big_price_per_1k_tokens=0.01,
        small_price_per_1k_tokens=0.001,
        prompt_tokens_big=1500,
        prompt_tokens_small=200,
        output_tokens=300,
    )
    # big: 0.018 per request, small: 0.0005 -> saving 0.0175 -> 2858 requests
    assert break_even_requests(c) == 2858
    worse = CostModel(10, 0.001, 0.002, 100, 100, 100)
    assert break_even_requests(worse) is None
