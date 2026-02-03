"""A command-line ticket tracker organised as Model, View and Controller."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Ticket:
    id: int
    title: str
    open: bool = True


class TicketModel:
    """Data and business rules; knows nothing about presentation."""

    def __init__(self) -> None:
        self._tickets: dict[int, Ticket] = {}
        self._next_id = 1

    def add(self, title: str) -> Ticket:
        if not title.strip():
            raise ValueError("title must not be empty")
        ticket = Ticket(self._next_id, title.strip())
        self._tickets[ticket.id] = ticket
        self._next_id += 1
        return ticket

    def close(self, ticket_id: int) -> Ticket:
        ticket = self._tickets.get(ticket_id)
        if ticket is None:
            raise KeyError(f"no ticket {ticket_id}")
        if not ticket.open:
            raise ValueError(f"ticket {ticket_id} is already closed")
        ticket.open = False
        return ticket

    def all(self) -> list[Ticket]:
        return list(self._tickets.values())


class TicketView:
    """Presentation only."""

    def line(self, ticket: Ticket) -> str:
        return f"#{ticket.id} [{'open' if ticket.open else 'closed'}] {ticket.title}"

    def listing(self, tickets: list[Ticket]) -> str:
        return "\n".join(self.line(t) for t in tickets) or "No tickets."

    def error(self, message: str) -> str:
        return f"Error: {message}"


class Controller:
    """Turns user input into model calls and picks the view output."""

    def __init__(self, model: TicketModel, view: TicketView) -> None:
        self.model = model
        self.view = view

    def handle(self, command: str) -> str:
        verb, _, rest = command.strip().partition(" ")
        try:
            match verb:
                case "add":
                    return "Added " + self.view.line(self.model.add(rest))
                case "close":
                    return "Closed " + self.view.line(self.model.close(int(rest)))
                case "list":
                    return self.view.listing(self.model.all())
                case _:
                    return self.view.error(f"unknown command {verb!r}")
        except (ValueError, KeyError) as exc:
            return self.view.error(str(exc).strip("'\""))


if __name__ == "__main__":
    controller = Controller(TicketModel(), TicketView())
    for line in ("add Printer jammed", "add VPN down", "close 1", "list"):
        print(controller.handle(line))
