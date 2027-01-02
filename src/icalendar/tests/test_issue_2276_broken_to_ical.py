"""Regression tests for issue #2276: vBroken.to_ical preserves raw values."""

from __future__ import annotations

import pytest

from icalendar import Event
from icalendar.prop.broken import vBroken


@pytest.mark.parametrize(
    "rrule_value",
    [
        "FREQ=WEEKLY;COUNT=-1;BYDAY=MO",
        "FREQ=WEEKLY;INTERVAL=0",
        "FREQ=WEEKLY;COUNT=abc",
    ],
)
def test_broken_rrule_round_trips_without_escaping(rrule_value: str) -> None:
    """Broken RRULE values are written back verbatim without escaping semicolons."""
    raw = f"BEGIN:VEVENT\r\nRRULE:{rrule_value}\r\nEND:VEVENT\r\n"
    event = Event.from_ical(raw)

    assert isinstance(event["RRULE"], vBroken)
    assert event.errors
    output = event.to_ical().decode()
    assert f"RRULE:{rrule_value}\r\n" in output


def test_broken_dtstart_with_comma_round_trips_without_escaping() -> None:
    """Broken properties containing commas are not escaped on serialization."""
    raw = "BEGIN:VEVENT\r\nDTSTART:20260101,invalid\r\nEND:VEVENT\r\n"
    event = Event.from_ical(raw)

    assert isinstance(event["DTSTART"], vBroken)
    assert event.errors
    assert "DTSTART:20260101,invalid\r\n" in event.to_ical().decode()


def test_vbroken_to_ical_preserves_raw_text() -> None:
    """vBroken.to_ical returns raw bytes without RFC 5545 TEXT escaping."""
    broken = vBroken(
        "FREQ=WEEKLY;COUNT=-1,extra",
        expected_type="recur",
        property_name="RRULE",
        parse_error=ValueError("out of range"),
    )
    assert broken.to_ical() == b"FREQ=WEEKLY;COUNT=-1,extra"
