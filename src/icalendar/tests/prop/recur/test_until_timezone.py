"""Regression tests for aware non-UTC UNTIL values in recurrence rules."""

from datetime import datetime, timezone
from xml.etree.ElementTree import Element
from zoneinfo import ZoneInfo

from icalendar import Event
from icalendar.prop import vRecur

UNTIL = datetime(2025, 1, 1, 10, 0, tzinfo=ZoneInfo("Europe/Berlin"))
UNTIL_UTC = datetime(2025, 1, 1, 9, 0, tzinfo=timezone.utc)


def recur() -> vRecur:
    return vRecur({"FREQ": ["DAILY"], "UNTIL": [UNTIL]})


def test_until_is_serialized_as_utc_in_ical():
    assert recur().to_ical() == b"FREQ=DAILY;UNTIL=20250101T090000Z"


def test_until_is_serialized_as_utc_in_jcal():
    assert recur().to_jcal("rrule")[3]["until"] == "2025-01-01T09:00:00Z"


def test_until_is_serialized_as_utc_in_xcal():
    element = Element("rrule")
    recur().to_xcal(element)
    assert element.findtext("recur/until") == "2025-01-01T09:00:00Z"
    assert element.find("recur/parameters") is None


def test_event_round_trip_preserves_the_until_instant():
    event = Event()
    event.add("DTSTART", datetime(2025, 1, 1, 0, 0, tzinfo=ZoneInfo("Europe/Berlin")))
    event.add("RRULE", recur())

    parsed = Event.from_ical(event.to_ical())

    assert parsed["RRULE"]["UNTIL"] == [UNTIL_UTC]
