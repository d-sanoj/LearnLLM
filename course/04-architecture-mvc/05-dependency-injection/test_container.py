import ast
import datetime as dt
from pathlib import Path

from ticketsvc.container import FixedClock, SequentialIds, build_for_test, build_production
from ticketsvc.service import TicketService


def test_fakes_make_output_predictable():
    service = build_for_test(dt.datetime(2026, 2, 1, 9, 30, tzinfo=dt.UTC))
    first, second = service.open_ticket("a"), service.open_ticket("b")
    assert (first.id, second.id) == ("T-001", "T-002")
    assert first.created_at == dt.datetime(2026, 2, 1, 9, 30, tzinfo=dt.UTC)


def test_production_wiring_uses_real_adapters():
    service = build_production()
    ticket = service.open_ticket("real")
    assert len(ticket.id) == 32
    assert ticket.created_at.tzinfo is not None


def test_service_accepts_any_matching_objects():
    clock = FixedClock(dt.datetime(2000, 1, 1, tzinfo=dt.UTC))
    service = TicketService(clock, SequentialIds())
    assert service.open_ticket("x").created_at.year == 2000


def test_service_module_imports_no_concrete_adapters():
    source = (Path(__file__).parent / "ticketsvc" / "service.py").read_text()
    imported = {n.module for n in ast.walk(ast.parse(source)) if isinstance(n, ast.ImportFrom)}
    assert not any(m and (m.startswith(".") or "container" in m) for m in imported)
    assert "uuid" not in source
