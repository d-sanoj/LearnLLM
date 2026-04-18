from query_transform import FakeGenerator, recall_at


def test_rewrites_keep_original_first() -> None:
    rw = FakeGenerator().rewrites("can I wfh", 3)
    assert rw[0] == "can I wfh"
    assert len(rw) == 3
    assert any("work from home" in r for r in rw)


def test_hyde_passage_looks_like_a_document() -> None:
    passage = FakeGenerator().hypothetical_answer("how much pto")
    assert "annual leave" in passage
    assert passage.endswith(".")


def test_transformations_improve_recall() -> None:
    plain = recall_at(1, "plain")
    assert recall_at(1, "multi") > plain
    assert recall_at(1, "hyde") > plain
    assert recall_at(1, "hyde") == 1.0
