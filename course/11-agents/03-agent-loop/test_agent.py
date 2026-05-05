from agent import Agent, Reply, ScriptedLLM, ToolCall, get_order, track

TOOLS = {"get_order": get_order, "track": track}


def test_multi_tool_run() -> None:
    llm = ScriptedLLM(
        [
            Reply(tool_calls=[ToolCall("get_order", {"order_id": "A1"})]),
            Reply(tool_calls=[ToolCall("track", {"carrier": "DHL"})]),
            Reply(text="Your order ships with DHL and arrives tomorrow."),
        ]
    )
    result = Agent(llm, TOOLS).run("Where is order A1?")
    assert result.stop_reason == "final_answer"
    assert "tomorrow" in (result.answer or "")
    assert len(result.steps) == 3
    last_messages = llm.seen[-1]
    assert [m["role"] for m in last_messages] == [
        "system",
        "user",
        "assistant",
        "tool",
        "assistant",
        "tool",
    ]


def test_tool_error_is_fed_back_and_agent_recovers() -> None:
    llm = ScriptedLLM(
        [
            Reply(tool_calls=[ToolCall("get_order", {"order_id": "ZZ"})]),
            Reply(tool_calls=[ToolCall("get_order", {"order_id": "A1"})]),
            Reply(text="Found it: shipped."),
        ]
    )
    result = Agent(llm, TOOLS).run("Where is my order?")
    assert result.steps[0].results[0].startswith("error: KeyError")
    assert result.answer == "Found it: shipped."


def test_step_limit() -> None:
    calls = [Reply(tool_calls=[ToolCall("track", {"carrier": f"C{i}"})]) for i in range(10)]
    result = Agent(ScriptedLLM(calls), TOOLS, max_steps=4).run("loop")
    assert result.stop_reason == "max_steps"
    assert len(result.steps) == 4


def test_repeated_call_detector() -> None:
    same = Reply(tool_calls=[ToolCall("track", {"carrier": "DHL"})])
    result = Agent(ScriptedLLM([same, same, same]), TOOLS).run("loop")
    assert result.stop_reason == "repeated_call"
    assert len(result.steps) == 2
