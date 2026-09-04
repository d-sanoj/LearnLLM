from tech_debt import REGISTER, DebtItem, hygiene, ranked


def test_ranking_prefers_high_interest_low_effort() -> None:
    order = [i.title for i in ranked(REGISTER)]
    assert order[0] == "No retries on LLM calls in triage"
    assert order[-1] == "Tickets DB migrations run by hand"
