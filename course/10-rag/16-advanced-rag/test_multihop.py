import pytest

from multihop import graph_path, retrieve, route, two_hop

QUESTION = "Who manages the team that owns the billing service?"


def test_single_hop_misses_the_manager() -> None:
    assert "managed by" not in retrieve(QUESTION)[0]


def test_two_hop_finds_manager_with_evidence() -> None:
    answer, evidence = two_hop(QUESTION)
    assert answer == "Priya Shah"
    assert evidence == [
        "The billing service is owned by the Payments team.",
        "The Payments team is managed by Priya Shah.",
    ]


def test_graph_traversal_agrees() -> None:
    path = graph_path("billing service", "managed_by")
    assert path[-1][2] == "Priya Shah"
    assert len(path) == 2
    assert graph_path("unknown", "managed_by") == []


@pytest.mark.parametrize(
    ("question", "target"),
    [
        ("Where is my order?", "orders_api"),
        ("How many holiday days do I get?", "hr_index"),
        ("Who owns the search service?", "engineering_index"),
    ],
)
def test_router(question: str, target: str) -> None:
    assert route(question) == target
