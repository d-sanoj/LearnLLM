import numpy as np

from chunk_recursive import markdown_sections, recursive_split, semantic_split

TEXT = "First paragraph is short.\n\nSecond paragraph is a bit longer than the first one.\n\nThird."


def test_recursive_respects_size() -> None:
    for size in (10, 25, 60, 200):
        chunks = recursive_split(TEXT, size)
        assert all(len(c) <= size for c in chunks)
        assert " ".join(chunks).split() == TEXT.split()


def test_recursive_prefers_paragraph_boundaries() -> None:
    chunks = recursive_split(TEXT, 60)
    assert chunks[0] == "First paragraph is short."
    assert chunks[1].startswith("Second paragraph")


def test_recursive_keeps_all_words() -> None:
    words = " ".join(f"word{i}" for i in range(200))
    chunks = recursive_split(words, 50)
    assert " ".join(chunks).split() == words.split()


def test_markdown_heading_paths() -> None:
    md = "# Policy\nIntro\n## Sick leave\nCall before 10.\n## Travel\nBook early.\n# Other\nX"
    secs = markdown_sections(md)
    assert [s.path for s in secs] == [
        ["Policy"],
        ["Policy", "Sick leave"],
        ["Policy", "Travel"],
        ["Other"],
    ]
    assert secs[1].with_header() == "Policy > Sick leave\nCall before 10."


def topic_embed(sentences: list[str]) -> np.ndarray:
    topics = [("cat", "dog", "pet"), ("tax", "bank", "money")]
    return np.array(
        [[sum(w in s for w in t) + 0.01 for t in topics] for s in sentences], dtype=np.float32
    )


def test_semantic_split_on_topic_change() -> None:
    sents = ["My cat likes the dog.", "A pet needs care.", "The bank raised money.", "Tax is due."]
    assert semantic_split(sents, topic_embed, 0.5) == [sents[:2], sents[2:]]
    assert semantic_split([], topic_embed) == []
