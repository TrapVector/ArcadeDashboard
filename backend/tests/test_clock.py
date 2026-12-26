from datetime import UTC, date, datetime, timedelta

import pytest

from backend.core.clock import FixedClock, SystemClock, venue_date


def test_system_clock_is_utc() -> None:
    assert SystemClock().now().tzinfo is UTC


def test_fixed_clock_moves_only_when_told() -> None:
    clock = FixedClock(datetime(2027, 1, 4, 12, 0, tzinfo=UTC))
    assert clock.now() == clock.now()
    clock.advance(timedelta(minutes=2))
    assert clock.now() == datetime(2027, 1, 4, 12, 2, tzinfo=UTC)


def test_naive_times_are_refused() -> None:
    naive = datetime(2027, 1, 4, 12, 0)  # noqa: DTZ001 - the point of the test
    with pytest.raises(ValueError, match="timezone-aware"):
        FixedClock(naive)
    with pytest.raises(ValueError, match="timezone-aware"):
        venue_date(naive)


@pytest.mark.parametrize(
    ("moment", "expected"),
    [
        (datetime(2027, 1, 4, 23, 30, tzinfo=UTC), date(2027, 1, 4)),  # winter: UTC
        (datetime(2027, 7, 5, 23, 30, tzinfo=UTC), date(2027, 7, 6)),  # summer: UTC+1
    ],
)
def test_venue_date_follows_the_uk_clock_change(moment: datetime, expected: date) -> None:
    assert venue_date(moment) == expected
