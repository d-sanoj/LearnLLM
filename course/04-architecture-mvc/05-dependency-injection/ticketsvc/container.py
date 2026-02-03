"""The composition root: the only module that knows concrete classes."""

from __future__ import annotations

import datetime as dt
import uuid

from .service import TicketService


class SystemClock:
    def now(self) -> dt.datetime:
        return dt.datetime.now(dt.UTC)


class UuidGenerator:
    def new_id(self) -> str:
        return uuid.uuid4().hex


class FixedClock:
    def __init__(self, moment: dt.datetime) -> None:
        self.moment = moment

    def now(self) -> dt.datetime:
        return self.moment


class SequentialIds:
    def __init__(self) -> None:
        self._n = 0

    def new_id(self) -> str:
        self._n += 1
        return f"T-{self._n:03d}"


def build_production() -> TicketService:
    return TicketService(SystemClock(), UuidGenerator())


def build_for_test(moment: dt.datetime | None = None) -> TicketService:
    moment = moment or dt.datetime(2026, 1, 1, tzinfo=dt.UTC)
    return TicketService(FixedClock(moment), SequentialIds())
