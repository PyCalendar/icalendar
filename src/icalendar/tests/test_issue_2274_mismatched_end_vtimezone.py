"""Tests for issue #2274: mismatched END:VTIMEZONE on non-Timezone components."""

from __future__ import annotations

import pytest

from icalendar import Calendar, Event, Timezone
from icalendar.timezone import tzp


@pytest.mark.parametrize(
    ("ical_input", "expected_name"),
    [
        ("BEGIN:VEVENT\nTZID:Custom/Issue2274Event\nEND:VTIMEZONE", "VEVENT"),
        ("BEGIN:VTODO\nTZID:Custom/Issue2274Todo\nEND:VTIMEZONE", "VTODO"),
        ("BEGIN:X-CUSTOM\nTZID:Custom/Issue2274Custom\nEND:VTIMEZONE", "X-CUSTOM"),
    ],
)
def test_mismatched_end_vtimezone_does_not_raise_attribute_error(
    ical_input: str, expected_name: str
) -> None:
    """Closing a non-Timezone component with END:VTIMEZONE skips timezone caching."""
    component = Calendar.from_ical(ical_input)
    assert component.name == expected_name
    assert tzp.timezone(str(component["TZID"])) is None


def test_mismatched_end_vtimezone_inside_calendar() -> None:
    """A mismatched END:VTIMEZONE nested in a VCALENDAR does not crash parsing."""
    ical_input = (
        "BEGIN:VCALENDAR\r\n"
        "VERSION:2.0\r\n"
        "PRODID:-//Test//EN\r\n"
        "BEGIN:VEVENT\r\n"
        "TZID:Custom/Issue2274Nested\r\n"
        "SUMMARY:Mismatched end tag\r\n"
        "END:VTIMEZONE\r\n"
        "END:VCALENDAR\r\n"
    )
    cal = Calendar.from_ical(ical_input)
    assert isinstance(cal, Calendar)
    assert len(cal.events) == 1
    assert isinstance(cal.events[0], Event)
    assert tzp.timezone("Custom/Issue2274Nested") is None


def test_valid_vtimezone_still_caches_timezone() -> None:
    """A genuine VTIMEZONE closed by END:VTIMEZONE is still cached as usual."""
    tzid = "Custom/Issue2274ValidTZ"
    ical_input = (
        "BEGIN:VCALENDAR\r\n"
        "VERSION:2.0\r\n"
        "PRODID:-//Test//EN\r\n"
        "BEGIN:VTIMEZONE\r\n"
        f"TZID:{tzid}\r\n"
        "BEGIN:STANDARD\r\n"
        "DTSTART:19700101T000000\r\n"
        "TZOFFSETFROM:+0200\r\n"
        "TZOFFSETTO:+0200\r\n"
        "END:STANDARD\r\n"
        "END:VTIMEZONE\r\n"
        "END:VCALENDAR\r\n"
    )
    cal = Calendar.from_ical(ical_input)
    assert len(cal.timezones) == 1
    assert isinstance(cal.timezones[0], Timezone)
    assert tzp.timezone(tzid) is not None
