"""A small ticket API used to demonstrate API testing techniques."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class TicketRow(Base):
    __tablename__ = "tickets"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120))
    owner: Mapped[str] = mapped_column(String(50))


class TicketIn(BaseModel):
    title: str = Field(min_length=3)


class TicketOut(BaseModel):
    id: int
    title: str
    owner: str


engine = create_engine("sqlite:///tickets.db")
SessionLocal = sessionmaker(bind=engine)
app = FastAPI(title="Tickets", version="1.0.0")


def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session


def current_user() -> str:
    return "anonymous"  # replaced by real authentication in module 16


SessionDep = Annotated[Session, Depends(get_session)]
UserDep = Annotated[str, Depends(current_user)]


@app.post("/tickets", status_code=201, response_model=TicketOut)
def create(payload: TicketIn, session: SessionDep, user: UserDep) -> TicketRow:
    if user == "anonymous":
        raise HTTPException(401, "login required")
    row = TicketRow(title=payload.title, owner=user)
    session.add(row)
    session.commit()
    return row


@app.get("/tickets/{ticket_id}", response_model=TicketOut)
def read(ticket_id: int, session: SessionDep, user: UserDep) -> TicketRow:
    row = session.get(TicketRow, ticket_id)
    if row is None or row.owner != user:
        raise HTTPException(404, "not found")  # 404, not 403: do not reveal other users' tickets
    return row
