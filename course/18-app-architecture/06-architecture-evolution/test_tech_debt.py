from tech_debt import REGISTER, DebtItem, hygiene, ranked


def test_ranking_prefers_high_interest_low_effort() -> None:
    order = [i.title for i in ranked(REGISTER)]
    assert order[0] == "No retries on LLM calls in triage"
    assert order[-1] == "Tickets DB migrations run by hand"


def test_hygiene_flags() -> None:
    flags = hygiene(REGISTER)
    assert flags == [
        "Tickets DB migrations run by hand: no owner",
        "Tickets DB migrations run by hand: older than 12 sprints (42 h already lost)",
    ]


def test_score_floor_on_effort() -> None:
    assert DebtItem("tiny", 1, 0, 0, "x").score == 2.0
