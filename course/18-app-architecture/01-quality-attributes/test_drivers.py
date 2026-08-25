from drivers import PLATFORM, Scenario, conflicts, drivers, utility_tree


def test_platform_scenarios_valid() -> None:
    assert all(s.problems() == [] for s in PLATFORM)
