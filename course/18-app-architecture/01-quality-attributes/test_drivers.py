from drivers import PLATFORM, Scenario, conflicts, drivers, utility_tree


def test_platform_scenarios_valid() -> None:
    assert all(s.problems() == [] for s in PLATFORM)


def test_vague_scenario_rejected() -> None:
    s = Scenario("performance", "user", "clicks", "app", "", "fast", "very fast", "X")
    problems = s.problems()
    assert "empty environment" in problems
    assert "response measure must contain a number" in problems
    assert any("H, M or L" in p for p in problems)


def test_ranking_and_tree() -> None:
    top = drivers(PLATFORM)
    assert [s.attribute for s in top[:2]] == ["performance", "output_quality"]
    assert "modifiability" not in {s.attribute for s in top}
    tree = utility_tree(PLATFORM)
    assert set(tree) == {
        "performance",
        "output_quality",
        "availability",
        "security",
        "modifiability",
    }


def test_conflicts_between_drivers() -> None:
    assert conflicts(PLATFORM) == ["bigger models answer better but slower"]
