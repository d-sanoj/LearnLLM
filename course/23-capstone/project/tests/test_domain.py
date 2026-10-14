from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

from support_platform.db import Repository, create_schema, make_engine
from support_platform.domain import Base, InvalidTransition, TicketStatus

PROJECT = Path(__file__).resolve().parents[1]


@pytest.fixture
def repo() -> Repository:
    engine = make_engine("sqlite+pysqlite:///:memory:")
    create_schema(engine)
    return Repository(engine)


def test_tickets_are_tenant_scoped(repo: Repository) -> None:
    ana = repo.add_user("acme", "Ana@Example.com")
    bob = repo.add_user("globex", "bob@example.com")
    t = repo.create_ticket(
        "acme", ana.id, "Refund missing", "I was charged twice", category="billing"
    )
    assert repo.get_user("acme", "ana@example.com") is not None
    assert repo.get_ticket("acme", t.id) is not None
    assert repo.get_ticket("globex", t.id) is None
    assert repo.list_tickets("globex") == []
    with pytest.raises(PermissionError):
        repo.create_ticket("acme", bob.id, "x", "y")


def test_status_transitions(repo: Repository) -> None:
    user = repo.add_user("acme", "c@example.com")
    t = repo.create_ticket("acme", user.id, "App crash", "Crashes on upload")
    with pytest.raises(InvalidTransition):
        repo.move_ticket("acme", t.id, TicketStatus.RESOLVED)
    repo.move_ticket("acme", t.id, TicketStatus.PENDING)
    assert repo.move_ticket("acme", t.id, TicketStatus.RESOLVED).status == "resolved"
    repo.create_ticket("acme", user.id, "Second", "body")
    assert repo.count_by_status("acme") == {"resolved": 1, "open": 1}
    with pytest.raises(LookupError):
        repo.move_ticket("globex", t.id, TicketStatus.OPEN)


def test_conversation_history(repo: Repository) -> None:
    repo.add_message("acme", "c1", "user", "hello")
    repo.add_message("acme", "c1", "assistant", "hi!")
    repo.add_message("globex", "c1", "user", "other tenant")
    assert repo.history("acme", "c1") == [("user", "hello"), ("assistant", "hi!")]


def test_migration_matches_models(tmp_path: Path) -> None:
    url = f"sqlite:///{tmp_path / 'migrated.db'}"
    cfg = Config(str(PROJECT / "alembic.ini"))
    cfg.set_main_option("script_location", str(PROJECT / "migrations"))
    cfg.set_main_option("sqlalchemy.url", url)
    command.upgrade(cfg, "head")
    insp = inspect(create_engine(url))
    migrated = {
        t: {c["name"] for c in insp.get_columns(t)}
        for t in insp.get_table_names()
        if t != "alembic_version"
    }
    models = {t.name: {c.name for c in t.columns} for t in Base.metadata.sorted_tables}
    assert migrated == models
    command.downgrade(cfg, "base")
    assert inspect(create_engine(url)).get_table_names() == ["alembic_version"]
