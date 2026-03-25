from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from .orm import Comment, Ticket


class TicketRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, title: str) -> Ticket:
        ticket = Ticket(title=title)
        self.session.add(ticket)
        self.session.flush()  # assigns the primary key without committing
        return ticket

    def get(self, ticket_id: int) -> Ticket | None:
        return self.session.get(Ticket, ticket_id)

    def list_by_status(self, status: str, limit: int = 20, offset: int = 0) -> Sequence[Ticket]:
        stmt = (
            select(Ticket)
            .where(Ticket.status == status)
            .order_by(Ticket.id)
            .limit(limit)
            .offset(offset)
        )
        return self.session.scalars(stmt).all()

    def add_comment(self, ticket_id: int, body: str) -> Comment:
        ticket = self.get(ticket_id)
        if ticket is None:
            raise KeyError(ticket_id)
        comment = Comment(body=body)
        ticket.comments.append(comment)
        self.session.flush()
        return comment

    def delete(self, ticket_id: int) -> None:
        ticket = self.get(ticket_id)
        if ticket is not None:
            self.session.delete(ticket)
