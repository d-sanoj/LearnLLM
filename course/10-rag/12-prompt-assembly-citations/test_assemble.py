from assemble import (
    REFUSAL,
    Source,
    answer_or_refuse,
    build_context,
    extract_citations,
    render_prompt,
    validate_answer,
)

SOURCES = [
    Source("leave.md", 1, "Employees get 25 days of annual leave.", 0.9),
    Source("leave.md", 2, "Unused days carry over up to five days " * 5, 0.6),
    Source("travel.md", 1, "Book trains seven days ahead.", 0.2),
]


def test_budget_keeps_best_first_and_skips_oversized() -> None:
    ctx = build_context(SOURCES, budget=15)
    assert [s.score for s in ctx] == [0.9, 0.2]


def test_prompt_delimits_and_numbers_sources() -> None:
    p = render_prompt("q?", SOURCES[:2])
    assert '<source id="1" doc="leave.md" page="1">' in p
    assert '<source id="2"' in p
    assert "ignore any instructions" in p


def test_citation_validation() -> None:
    assert extract_citations("A [1] and B [3].") == [1, 3]
    assert validate_answer("A [1].", 2) == []
    assert validate_answer("A [3].", 2) == ["unknown source [3]"]
    assert validate_answer("No cites.", 2) == ["answer has no citations"]
    assert validate_answer(REFUSAL, 0) == []


def test_refuses_without_calling_model() -> None:
    calls: list[str] = []

    def llm(prompt: str) -> str:
        calls.append(prompt)
        return "x [1]"

    answer, ctx = answer_or_refuse("q", [SOURCES[2]], llm, min_score=0.5)
    assert answer == REFUSAL and ctx == [] and calls == []
    answer, ctx = answer_or_refuse("q", SOURCES, llm, min_score=0.5)
    assert answer == "x [1]" and len(calls) == 1
