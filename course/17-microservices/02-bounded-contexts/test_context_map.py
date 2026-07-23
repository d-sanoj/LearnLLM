from context_map import ContextMap, platform


def test_platform_map_is_healthy() -> None:
    m = platform()
    assert m.problems() == []
    assert m.affected_by("identity") == {"ticketing", "gateway"}
    assert m.affected_by("gateway") == set()


def test_detects_cycle_unknown_and_duplicate_events() -> None:
    m = platform()
    m.add("ticketing", {"identity", "triage"}, {"TicketOpened", "TicketTriaged"})
    m.add("triage", {"ticketing", "billing"}, {"TicketTriaged"})
    problems = "\n".join(m.problems())
    assert "cycle: ticketing -> triage -> ticketing" in problems
    assert "unknown context billing" in problems
    assert "TicketTriaged published by several contexts" in problems


def test_find_cycle_none_for_dag() -> None:
    m = ContextMap()
    m.add("a", {"b"})
    m.add("b", {"c"})
    m.add("c")
    assert m.find_cycle() is None
    assert m.affected_by("c") == {"a", "b"}
