import pytest
from sqlalchemy import func, inspect, select

from app.db import make_engine, make_session_factory
from app.orm import Base, Comment
from app.repo import TicketRepository


@pytest.fixture
def session():
    engine = make_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    factory = make_session_factory(engine)
    with factory() as s:
        yield s


def test_add_and_get(session):
    repo = TicketRepository(session)
    ticket = repo.add("Printer jammed")
    session.commit()
    assert ticket.id == 1
    assert repo.get(1).title == "Printer jammed" and repo.get(1).status == "open"
    assert repo.get(1).created_at is not None


def test_list_by_status_is_ordered_and_paginated(session):
    repo = TicketRepository(session)
    for i in range(5):
        repo.add(f"t{i}")
    repo.get(2).status = "closed"
    session.commit()
    assert [t.title for t in repo.list_by_status("open", limit=2)] == ["t0", "t2"]
    assert [t.title for t in repo.list_by_status("open", limit=2, offset=2)] == ["t3", "t4"]


def test_comments_and_cascade_delete(session):
    repo = TicketRepository(session)
    ticket = repo.add("VPN down")
    repo.add_comment(ticket.id, "Investigating")
    session.commit()
    assert [c.body for c in repo.get(ticket.id).comments] == ["Investigating"]
    repo.delete(ticket.id)
    session.commit()
    assert session.scalar(select(func.count()).select_from(Comment)) == 0
    with pytest.raises(KeyError):
        repo.add_comment(999, "x")


def test_rollback_discards_changes(session):
    repo = TicketRepository(session)
    repo.add("temporary")
    session.rollback()
    assert repo.list_by_status("open") == []


def test_status_index_exists(session):
    indexes = inspect(session.get_bind()).get_indexes("tickets")
    assert any(ix["column_names"] == ["status"] for ix in indexes)
