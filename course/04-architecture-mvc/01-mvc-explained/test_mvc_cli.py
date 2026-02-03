import pytest

from mvc_cli import Controller, TicketModel, TicketView


def test_model_rules_without_any_view():
    model = TicketModel()
    ticket = model.add("  Printer jammed ")
    assert ticket.title == "Printer jammed" and ticket.open
    model.close(ticket.id)
    with pytest.raises(ValueError, match="already closed"):
        model.close(ticket.id)
    with pytest.raises(KeyError):
        model.close(99)
    with pytest.raises(ValueError):
        model.add("   ")


def test_view_formats_without_a_model():
    from mvc_cli import Ticket

    view = TicketView()
    assert view.line(Ticket(3, "VPN down")) == "#3 [open] VPN down"
    assert view.listing([]) == "No tickets."


def test_controller_flow():
    c = Controller(TicketModel(), TicketView())
    assert c.handle("add Printer jammed") == "Added #1 [open] Printer jammed"
    assert c.handle("add VPN down") == "Added #2 [open] VPN down"
    assert c.handle("close 1") == "Closed #1 [closed] Printer jammed"
    assert c.handle("list").splitlines() == ["#1 [closed] Printer jammed", "#2 [open] VPN down"]


def test_controller_reports_errors_through_the_view():
    c = Controller(TicketModel(), TicketView())
    assert c.handle("close 5") == "Error: no ticket 5"
    assert c.handle("add ").startswith("Error: title must not be empty")
    assert c.handle("explode") == "Error: unknown command 'explode'"
    assert c.handle("close abc").startswith("Error:")
