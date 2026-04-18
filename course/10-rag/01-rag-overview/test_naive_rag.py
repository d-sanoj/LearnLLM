import pytest

from naive_rag import NaiveRAG, build_prompt, load_chunks


@pytest.fixture(scope="module")
def rag() -> NaiveRAG:
    return NaiveRAG(load_chunks())


def test_chunks_skip_headings() -> None:
    chunks = load_chunks()
    assert len(chunks) == 6
    assert all(not c.text.startswith("#") for c in chunks)


@pytest.mark.parametrize(
    ("question", "source", "fact"),
    [
        ("How many days of paid annual leave do employees receive?", "leave-policy.md", "25 days"),
        ("What is the daily meal allowance during travel?", "expenses-policy.md", "60 euros"),
        ("When must expense claims be submitted?", "expenses-policy.md", "30 days"),
    ],
)
def test_answers_cite_the_right_source(
    rag: NaiveRAG, question: str, source: str, fact: str
) -> None:
    answer, ctx = rag.ask(question)
    assert fact in answer
    assert "[" in answer
    assert ctx[0].source == source


def test_out_of_scope_is_refused(rag: NaiveRAG) -> None:
    answer, _ = rag.ask("Who founded the company?")
    assert answer == "I don't know"


def test_prompt_numbers_sources() -> None:
    chunks = load_chunks()[:2]
    prompt = build_prompt("q?", chunks)
    assert "[1] (" in prompt and "[2] (" in prompt and "only the sources" in prompt
