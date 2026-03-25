from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text

HERE = Path(__file__).parent


@pytest.fixture
def alembic_cfg(tmp_path, monkeypatch):
    url = f"sqlite:///{tmp_path / 'test.db'}"
    monkeypatch.setenv("DATABASE_URL", url)
    cfg = Config(str(HERE / "alembic.ini"))
    return cfg, create_engine(url)


def columns(engine):
    return {c["name"] for c in inspect(engine).get_columns("tickets")}


def test_upgrade_to_head_creates_schema(alembic_cfg):
    cfg, engine = alembic_cfg
    command.upgrade(cfg, "head")
    assert columns(engine) == {"id", "title", "status", "priority"}
    with engine.connect() as conn:
        assert conn.scalar(text("select version_num from alembic_version")) == "0002"


def test_downgrade_keeps_existing_rows(alembic_cfg):
    cfg, engine = alembic_cfg
    command.upgrade(cfg, "head")
    with engine.begin() as conn:
        conn.execute(text("insert into tickets (title) values ('Printer jammed')"))
        assert conn.scalar(text("select priority from tickets")) == "normal"
    command.downgrade(cfg, "-1")
    assert "priority" not in columns(engine)
    with engine.connect() as conn:
        assert conn.scalar(text("select title from tickets")) == "Printer jammed"


def test_full_round_trip(alembic_cfg):
    cfg, engine = alembic_cfg
    command.upgrade(cfg, "head")
    command.downgrade(cfg, "base")
    assert not inspect(engine).has_table("tickets")
