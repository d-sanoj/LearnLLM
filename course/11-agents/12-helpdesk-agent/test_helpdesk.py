import json

from helpdesk.agent import Call, HelpdeskAgent, Reply, Scenario, ScriptedLLM, evaluate
from helpdesk.tools import Tickets, search_kb


def test_kb_search() -> None:
    hits = search_kb("printer error E1047")
    assert hits[0]["id"] == "kb-printer"
    assert search_kb("zzz") == []
