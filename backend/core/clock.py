"""The injectable clock. Nothing else in the backend may read the time (lint-enforced)."""

from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from typing import Protocol
from zoneinfo import ZoneInfo

VENUE_TIMEZONE = ZoneInfo("Europe/London")


class Clock(Protocol):
    def now(self) -> datetime:
        """The current moment, timezone-aware, in UTC."""
        ...


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(UTC)  # noqa: TID251 - the one place the real time is read


@dataclass
class FixedClock:
    """A clock for tests: stands still until told to move."""

    current: datetime

    def __post_init__(self) -> None:
        if self.current.tzinfo is None:
            raise ValueError("FixedClock needs a timezone-aware datetime")

    def now(self) -> datetime:
        return self.current.astimezone(UTC)

    def advance(self, by: timedelta) -> None:
        self.current = self.now() + by


def venue_date(moment: datetime) -> date:
    """The calendar date at the venue. (A trading day also depends on close-out: spec R18.)"""
    if moment.tzinfo is None:
        raise ValueError("venue_date needs a timezone-aware datetime")
    return moment.astimezone(VENUE_TIMEZONE).date()
