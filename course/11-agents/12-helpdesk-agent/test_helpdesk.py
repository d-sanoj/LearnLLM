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
