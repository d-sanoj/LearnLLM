from memory import ConversationBuffer, LongTermMemory, fake_summarizer

DAY = 86400.0


def test_buffer_evicts_into_summary() -> None:
    buf = ConversationBuffer(max_tokens=12, summarize=fake_summarizer)
    buf.add("user: my name is Ana")
    buf.add("assistant: hello Ana")
    buf.add("user: I prefer vegetarian food")
    buf.add("assistant: noted")
    ctx = buf.context()
    assert ctx[0] == "Summary of earlier conversation: my name is Ana"
    assert ctx[-1] == "assistant: noted"
    assert sum(len(t.split()) for t in buf.turns) <= 12


def test_long_term_relevance() -> None:
    ltm = LongTermMemory(recency_weight=0.0)
    ltm.write("user is allergic to peanuts", now=0)
    ltm.write("user works in the Lisbon office", now=0)
    assert ltm.recall("which office is the user in", now=0, k=1) == [
        "user works in the Lisbon office"
    ]


def test_recency_breaks_ties() -> None:
    ltm = LongTermMemory(half_life_days=7, recency_weight=0.5)
    ltm.write("favourite editor is vim", now=0)
    ltm.write("favourite editor is vscode", now=60 * DAY)
    assert ltm.recall("favourite editor", now=61 * DAY, k=1) == ["favourite editor is vscode"]


def test_forget() -> None:
    ltm = LongTermMemory()
    mid = ltm.write("secret preference", now=0)
    ltm.forget(mid)
    assert ltm.recall("secret preference", now=0) == []
