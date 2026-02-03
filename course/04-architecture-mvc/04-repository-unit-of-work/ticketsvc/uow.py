from __future__ import annotations

from types import TracebackType

from .models import Ticket
from .repository import TicketRepository


class UnitOfWork:
    """Roll the repository back to its starting state if the block fails."""

    def __init__(self, repository: TicketRepository) -> None:
        self.repository = repository
        self._before: dict[int, Ticket] = {}

    def __enter__(self) -> UnitOfWork:
        self._before = self.repository.snapshot()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if exc_type is not None:
            self.repository.restore(self._before)
        # Returning None lets the exception propagate: we never swallow errors.
