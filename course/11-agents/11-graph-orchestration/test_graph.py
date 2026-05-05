import pytest

from graph import END, Graph, RecursionLimit, build_reply_graph


def test_interrupt_then_resume() -> None:
    outbox: list[str] = []
    g = build_reply_graph(outbox)
    first = g.run({"customer": "Ana"}, thread_id="t1")
    assert first.status == "interrupted" and first.next_node == "send"
    assert first.state["revisions"] == 1
    assert outbox == []
    second = g.run({}, thread_id="t1", resume=True)
    assert second.status == "done" and second.state["sent"] is True
    assert outbox == ["Dear Ana, we're sorry. Thanks."]


def test_threads_are_isolated() -> None:
    g = build_reply_graph([])
    g.run({"customer": "A"}, thread_id="a")
    g.run({"customer": "B"}, thread_id="b")
    assert g.checkpoints["a"].state["customer"] == "A"
    assert g.checkpoints["b"].state["customer"] == "B"


def test_conditional_branching() -> None:
    g = Graph()
    g.add_node("start", lambda s: {})
    g.add_node("even", lambda s: {"label": "even"})
    g.add_node("odd", lambda s: {"label": "odd"})
    g.add_conditional_edge("start", lambda s: "even" if s["n"] % 2 == 0 else "odd")
    g.add_edge("even", END).add_edge("odd", END)
    assert g.run({"n": 4}, "x").state["label"] == "even"
    assert g.run({"n": 3}, "y").state["label"] == "odd"


def test_recursion_limit() -> None:
    g = Graph()
    g.add_node("loop", lambda s: {"i": s.get("i", 0) + 1})
    g.add_edge("loop", "loop")
    with pytest.raises(RecursionLimit):
        g.run({}, "z", limit=5)
    assert g.checkpoints["z"].state["i"] == 5
