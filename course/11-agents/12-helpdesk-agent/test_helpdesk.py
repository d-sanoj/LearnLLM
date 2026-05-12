import json

from helpdesk.agent import Call, HelpdeskAgent, Reply, Scenario, ScriptedLLM, evaluate
from helpdesk.tools import Tickets, search_kb


def test_kb_search() -> None:
    hits = search_kb("printer error E1047")
    assert hits[0]["id"] == "kb-printer"
    assert search_kb("zzz") == []


def test_kb_answer_scenario() -> None:
    llm = ScriptedLLM(
        [
            Reply(calls=[Call("search_kb", {"query": "vpn not connecting"})]),
            Reply(text="Restart the VPN client and check the corporate Wi-Fi [kb-vpn]."),
        ]
    )
    run = HelpdeskAgent(llm, Tickets()).run("My VPN is not connecting")
    assert run.stop == "answer"
    assert "kb-vpn" in run.trace[0].result


def test_ticket_creation() -> None:
    tickets = Tickets()
    llm = ScriptedLLM(
        [
            Reply(
                calls=[Call("create_ticket", {"title": "Laptop screen broken", "priority": "high"})]
            ),
            Reply(text="Created T-1."),
        ]
    )
    run = HelpdeskAgent(llm, tickets).run("screen broken")
    assert json.loads(run.trace[0].result)["id"] == "T-1"
    assert tickets.items["T-1"]["priority"] == "high"


def test_password_reset_requires_approval() -> None:
    script = [Reply(calls=[Call("reset_password", {"username": "ana"})]), Reply(text="done")]
    tickets = Tickets()
    denied = HelpdeskAgent(ScriptedLLM(list(script)), tickets).run("reset my password")
    assert "requires human approval" in denied.trace[0].result
    assert tickets.resets == []
    HelpdeskAgent(ScriptedLLM(list(script)), tickets, approve=lambda t, a: True).run("reset")
    assert tickets.resets == ["ana"]


def test_step_limit() -> None:
    run = HelpdeskAgent(ScriptedLLM([]), Tickets(), max_steps=3).run("loop forever")
    assert run.stop == "max_steps" and len(run.trace) == 3


def test_scenario_evaluation() -> None:
    scenarios = [
        Scenario(
            "kb",
            "printer E1047",
            [
                Reply(calls=[Call("search_kb", {"query": "printer E1047"})]),
                Reply(text="Refill the tray [kb-printer]."),
            ],
            "kb-printer",
            ["search_kb"],
        ),
        Scenario(
            "reset-approved",
            "reset",
            [
                Reply(calls=[Call("reset_password", {"username": "bo"})]),
                Reply(text="Reset link sent."),
            ],
            "Reset link",
            ["reset_password"],
            approve=True,
        ),
        Scenario("runaway", "x", [], "anything", []),
    ]
    summary = evaluate(scenarios)
    assert summary["success_rate"] == 2 / 3
    assert summary["avg_tool_calls"] == (1 + 1 + 5) / 3
