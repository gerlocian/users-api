from datetime import UTC, datetime
from typing import Protocol


class Clock(Protocol):
    """The only source of the current time: every timestamp and expiry decision goes through it."""

    def now(self) -> datetime: ...


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(UTC)


_system_clock = SystemClock()


def get_clock() -> Clock:
    """FastAPI dependency; tests override it with a FakeClock."""
    return _system_clock
