"""An MCP server exposing helpdesk ticket tools, a resource and a prompt."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel

Priority = Literal["low", "normal", "high"]


class Ticket(BaseModel):
    id: str
    title: str
    priority: Priority
    status: Literal["open", "closed"] = "open"


@dataclass
class TicketStore:
    tickets: dict[str, Ticket] = field(default_factory=dict)

    def create(self, title: str, priority: Priority) -> Ticket:
        t = Ticket(id=f"T-{len(self.tickets) + 1}", title=title, priority=priority)
        self.tickets[t.id] = t
        return t


def build_server(store: TicketStore | None = None) -> FastMCP:
    db = store or TicketStore()
    mcp = FastMCP("tickets")

    @mcp.tool()
    def create_ticket(title: str, priority: Priority = "normal") -> Ticket:
        """Create a helpdesk ticket. Use when the user reports a problem."""
        if not title.strip():
            raise ValueError("title must not be empty")
        return db.create(title.strip(), priority)

    @mcp.tool()
    def list_tickets(status: Literal["open", "closed"] = "open") -> list[Ticket]:
        """List tickets by status."""
        return [t for t in db.tickets.values() if t.status == status]

    @mcp.tool()
    def close_ticket(ticket_id: str) -> Ticket:
        """Close a ticket by ID, e.g. T-1."""
        if ticket_id not in db.tickets:
            raise ValueError(f"no ticket {ticket_id}")
        db.tickets[ticket_id].status = "closed"
        return db.tickets[ticket_id]

    @mcp.resource("tickets://open")
    def open_tickets() -> str:
        """Open tickets as plain text, one per line."""
        rows = [
            f"{t.id} [{t.priority}] {t.title}" for t in db.tickets.values() if t.status == "open"
        ]
        return "\n".join(rows) or "no open tickets"

    @mcp.prompt()
    def triage(ticket_title: str) -> str:
        """Prompt template for triaging a ticket."""
        return f"Classify the priority (low/normal/high) of this ticket and explain briefly: {ticket_title}"

    return mcp


if __name__ == "__main__":
    build_server().run()
