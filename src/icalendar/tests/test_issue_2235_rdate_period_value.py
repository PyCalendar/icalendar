"""Tests for VALUE=PERIOD on RDATE lists of periods.

See https://github.com/PyCalendar/icalendar/issues/2235
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import pytest

from icalendar import Event, vDDDLists, vPeriod


@pytest.mark.parametrize("method", ["rdates", "add"])
def test_rdate_single_period_sets_value_period(method: str) -> None:
    """Setting or adding a list with a period emits VALUE=PERIOD."""
    start = datetime(2025, 6, 12, 12, tzinfo=timezone.utc)
    period = (start, timedelta(hours=1))
    event = Event()
    if method == "rdates":
        event.rdates = [period]
    else:
        event.add("RDATE", [period])

    assert event["RDATE"].params["VALUE"] == "PERIOD"
    assert b"RDATE;VALUE=PERIOD:20250612T120000Z/PT1H" in event.to_ical()


@pytest.mark.parametrize("method", ["rdates", "add"])
def test_rdate_multiple_periods_round_trip(method: str) -> None:
    """Multiple periods in one RDATE list emit VALUE=PERIOD and round-trip."""
    p1 = (datetime(2025, 6, 12, 12, tzinfo=timezone.utc), timedelta(hours=1))
    p2 = (
        datetime(2025, 6, 13, 14, tzinfo=timezone.utc),
        datetime(2025, 6, 13, 15, 30, tzinfo=timezone.utc),
    )
    event = Event()
    if method == "rdates":
        event.rdates = [p1, p2]
    else:
        event.add("RDATE", [p1, p2])

    ical = event.to_ical()
    assert (
        b"RDATE;VALUE=PERIOD:20250612T120000Z/PT1H,20250613T140000Z/20250613T153000Z"
        in ical
    )

    parsed = Event.from_ical(ical)
    assert parsed.rdates == event.rdates
    assert parsed["RDATE"].params["VALUE"] == "PERIOD"


def test_rdate_datetime_list_has_no_value_param() -> None:
    """Plain datetime lists continue to omit VALUE (default DATE-TIME)."""
    dt = datetime(2025, 6, 12, 12, tzinfo=timezone.utc)
    event = Event()
    event.rdates = [dt]

    assert "VALUE" not in event["RDATE"].params
    assert b"RDATE:20250612T120000Z" in event.to_ical()


def test_rdate_date_list_sets_value_date() -> None:
    """Plain date lists continue to emit VALUE=DATE."""
    event = Event()
    event.rdates = [date(2025, 6, 12)]

    assert event["RDATE"].params["VALUE"] == "DATE"
    assert b"RDATE;VALUE=DATE:20250612" in event.to_ical()


def test_vdddlists_preserves_explicit_value_param() -> None:
    """Explicit VALUE parameter on vDDDLists is preserved without duplication."""
    period = (datetime(2025, 6, 12, 12, tzinfo=timezone.utc), timedelta(hours=1))
    ddd_list = vDDDLists([period], params={"VALUE": "PERIOD"})

    assert ddd_list.params.get("VALUE") == "PERIOD"
    assert list(ddd_list.params.keys()) == ["VALUE"]


def test_add_vperiod_unchanged() -> None:
    """Passing vPeriod directly to Event.add keeps emitting VALUE=PERIOD."""
    period = (datetime(2025, 6, 12, 12, tzinfo=timezone.utc), timedelta(hours=1))
    event = Event()
    event.add("RDATE", vPeriod(period))

    assert event["RDATE"].params["VALUE"] == "PERIOD"
    assert b"RDATE;VALUE=PERIOD:20250612T120000Z/PT1H" in event.to_ical()
