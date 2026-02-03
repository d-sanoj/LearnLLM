import ast
from pathlib import Path

import pytest

from ticketsvc import api
from ticketsvc.repository import InMemoryTicketRepository
from ticketsvc.service import TicketService

PKG = Path(__file__).parent / "ticketsvc"
LAYER_ORDER = ["models", "repository", "service", "api"]  # low -> high


def imported_layers(module: str) -> set[str]:
    tree = ast.parse((PKG / f"{module}.py").read_text())
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level == 1 and node.module:
            found.add(node.module.split(".")[0])
    return found


@pytest.mark.parametrize("module", LAYER_ORDER)
def test_dependency_rule_imports_only_point_down(module):
    allowed = set(LAYER_ORDER[: LAYER_ORDER.index(module)])
    assert imported_layers(module) <= allowed, f"{module} imports a higher layer"


@pytest.fixture
def service():
    return TicketService(InMemoryTicketRepository())


def test_service_rules_without_api(service):
    ticket = service.open_ticket("  VPN down ")
    assert ticket.title == "VPN down"
    service.close_ticket(ticket.id)
    with pytest.raises(ValueError, match="only open"):
        service.close_ticket(ticket.id)


def test_api_translates_errors_to_status_codes(service):
    assert api.post_ticket(service, {"title": ""})[0] == 422
    status, body = api.post_ticket(service, {"title": "Printer"})
    assert (status, body["status"]) == (201, "open")
    assert api.close_ticket(service, body["id"])[0] == 200
    assert api.close_ticket(service, body["id"])[0] == 409
    assert api.close_ticket(service, 99)[0] == 404
    assert api.get_tickets(service)[1][0]["status"] == "closed"
