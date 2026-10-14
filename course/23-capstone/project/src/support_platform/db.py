"""Engine, sessions and a tenant-scoped repository."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, create_engine, event, func, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from support_platform.domain import Base, Message, Ticket, TicketStatus, User


def make_engine(url: str) -> Engine:
    kwargs: dict[str, object] = {}
    if url.startswith("sqlite") and ":memory:" in url:
        kwargs = {"poolclass": StaticPool, "connect_args": {"check_same_thread": False}}
    engine = create_engine(url, **kwargs)  # type: ignore[arg-type]
    if url.startswith("sqlite"):

        @event.listens_for(engine, "connect")
        def _fk_on(dbapi_conn, _record):  # type: ignore[no-untyped-def]
            dbapi_conn.execute("PRAGMA foreign_keys=ON")

    return engine


def create_schema(engine: Engine) -> None:
    Base.metadata.create_all(engine)


class Repository:
    def __init__(self, engine: Engine) -> None:
        self._sessions = sessionmaker(engine, expire_on_commit=False)

    @contextmanager
    def session(self) -> Iterator[Session]:
        with self._sessions.begin() as s:
            yield s

    def add_user(self, tenant: str, email: str, role: str = "customer") -> User:
        with self.session() as s:
            user = User(tenant=tenant, email=email.lower(), role=role)
            s.add(user)
            s.flush()
            return user

    def get_user(self, tenant: str, email: str) -> User | None:
        with self.session() as s:
            return s.scalar(select(User).where(User.tenant == tenant, User.email == email.lower()))

    def create_ticket(
        self,
        tenant: str,
        user_id: int,
        subject: str,
        body: str,
        category: str = "other",
        priority: str = "normal",
    ) -> Ticket:
        with self.session() as s:
            owner = s.get(User, user_id)
            if owner is None or owner.tenant != tenant:
                raise PermissionError("user does not belong to this tenant")
            ticket = Ticket(
                tenant=tenant,
                user_id=user_id,
                subject=subject[:200],
                body=body,
                category=category,
                priority=priority,
            )
            s.add(ticket)
            s.flush()
            return ticket

    def get_ticket(self, tenant: str, ticket_id: int) -> Ticket | None:
        with self.session() as s:
            t = s.get(Ticket, ticket_id)
            return t if t is not None and t.tenant == tenant else None

    def list_tickets(
        self, tenant: str, status: str | None = None, user_id: int | None = None
    ) -> list[Ticket]:
        with self.session() as s:
            q = select(Ticket).where(Ticket.tenant == tenant).order_by(Ticket.id)
            if status:
                q = q.where(Ticket.status == status)
            if user_id is not None:
                q = q.where(Ticket.user_id == user_id)
            return list(s.scalars(q))

    def move_ticket(self, tenant: str, ticket_id: int, new: TicketStatus) -> Ticket:
        with self.session() as s:
            t = s.get(Ticket, ticket_id)
            if t is None or t.tenant != tenant:
                raise LookupError("ticket not found")
            t.transition(new)
            return t

    def count_by_status(self, tenant: str) -> dict[str, int]:
        with self.session() as s:
            rows = s.execute(
                select(Ticket.status, func.count())
                .where(Ticket.tenant == tenant)
                .group_by(Ticket.status)
            )
            return {
                status: n for status, n in rows
            }  # 2.1: rows unpack directly (.tuples() is deprecated)

    def add_message(self, tenant: str, conversation_id: str, role: str, content: str) -> None:
        with self.session() as s:
            s.add(
                Message(tenant=tenant, conversation_id=conversation_id, role=role, content=content)
            )

    def history(self, tenant: str, conversation_id: str) -> list[tuple[str, str]]:
        with self.session() as s:
            q = (
                select(Message.role, Message.content)
                .where(Message.tenant == tenant, Message.conversation_id == conversation_id)
                .order_by(Message.id)
            )
            return [(r, c) for r, c in s.execute(q)]
