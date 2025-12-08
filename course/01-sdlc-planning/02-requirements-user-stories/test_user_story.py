import pytest

from user_story import Story, check_story, parse_scenario, parse_story

SCENARIO = "Given a ticket about a password reset\nWhen the service classifies it\nThen the category is account-access"


def test_parse_story_extracts_parts():
    s = parse_story("As a support agent, I want tickets labelled so that triage is consistent.")
    assert (s.role, s.want, s.benefit) == (
        "support agent",
        "tickets labelled",
        "triage is consistent",
    )


def test_parse_story_rejects_other_shapes():
    with pytest.raises(ValueError):
        parse_story("Make it better")


def test_vague_words_and_missing_scenario_flagged():
    s = parse_story("As a user, I want a fast and easy search so that I am happy")
    problems = check_story(s)
    assert any("vague" in p and "fast" in p for p in problems)
    assert "no acceptance scenario" in problems


def test_good_story_passes():
    s = parse_story("As an agent, I want tickets labelled so that triage is consistent")
    s.scenarios.append(parse_scenario(SCENARIO))
    assert check_story(s) == []


def test_scenario_must_be_given_when_then():
    with pytest.raises(ValueError):
        parse_scenario("When something\nThen something")
    assert parse_scenario(SCENARIO)[2] == "the category is account-access"


def test_story_dataclass_defaults():
    assert Story("a", "b", "c").scenarios == []
