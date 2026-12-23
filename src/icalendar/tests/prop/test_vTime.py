"""Test vTime property."""

from datetime import UTC, time

from icalendar.prop import vTime


def test_ical_value():
    """ical_value returns the time value."""
    value = time(8, 30, 0)
    ical_time = vTime(value).ical_value
    assert ical_time == value
    assert type(ical_time) is time


def test_ical_value_utc():
    """ical_value keeps the UTC timezone."""
    value = time(13, 30, 0, tzinfo=UTC)
    assert vTime(value).ical_value == value


def test_from_ical_with_tzid(tzp):
    """from_ical keeps the timezone of the TZID parameter (RFC 5545 form 3)."""
    result = vTime.from_ical("TZID=America/New_York:083000")
    assert result.tzinfo is not None
    assert result == tzp.localize(time(8, 30), "America/New_York")


def test_from_ical_tzid_and_timezone_arg(tzp):
    """An explicit timezone argument takes precedence over TZID=."""
    result = vTime.from_ical("TZID=America/New_York:083000", "Europe/Berlin")
    assert result.tzinfo is not None
    assert result == tzp.localize(time(8, 30), "Europe/Berlin")
