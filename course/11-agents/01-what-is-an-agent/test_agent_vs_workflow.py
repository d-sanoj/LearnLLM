from agent_vs_workflow import SCRIPT, ScriptedLLM, react_agent, workflow


def test_workflow_and_agent_agree() -> None:
    answer, _ = react_agent("weather at next meeting", ScriptedLLM(SCRIPT))
    assert answer == workflow() == "It will be sunny, 24°C in Lisbon."


def test_transcript_has_react_structure() -> None:
    _, log = react_agent("weather at next meeting", ScriptedLLM(SCRIPT))
    lines = [line.split(":")[0] for line in log.splitlines()[1:]]
    assert lines == [
        "Thought",
        "Action",
        "Observation",
        "Thought",
        "Action",
        "Observation",
        "Thought",
        "Final Answer",
    ]
    assert "Observation: Quarterly review in Lisbon" in log


def test_step_limit_stops_runaway_agent() -> None:
    llm = ScriptedLLM([])
    answer, _ = react_agent("anything", llm, max_steps=3)
    assert answer is None
    assert llm.calls == 3


def test_unknown_tool_becomes_observation() -> None:
    llm = ScriptedLLM(["Action: launch_rockets[now]", "Final Answer: done"])
    answer, log = react_agent("x", llm)
    assert "error: unknown tool launch_rockets" in log
    assert answer == "done"
