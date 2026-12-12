"""Regression tests for issue #2225.

vGeo and vRecur must not silently build a wrong value from a string they
cannot parse. Instead, they raise ``ValueError``.
"""

import pytest

from icalendar import Event
from icalendar.prop import vGeo, vRecur


@pytest.mark.parametrize(
    ("value", "latitude", "longitude"),
    [
        ("37.386013;-122.082932", 37.386013, -122.082932),
        ("37;-122", 37.0, -122.0),
        ("+1.2;-3.4", 1.2, -3.4),
    ],
)
def test_vGeo_parses_a_valid_string(value, latitude, longitude):
    """A valid 'lat;lon' string is parsed like from_ical."""
    geo = vGeo(value)
    assert (geo.latitude, geo.longitude) == (latitude, longitude)
    assert vGeo(value) == vGeo((latitude, longitude))


@pytest.mark.parametrize(
    "value",
    [
        "37",  # only one component
        "g",  # not a number
        "37;abc",
        "nan;0.0",
        "37.386013;-122.082932;0.0",  # too many components
    ],
)
def test_vGeo_raises_value_error_on_invalid_string(value):
    """An invalid string raises ValueError instead of misparsing it."""
    with pytest.raises(ValueError):
        vGeo(value)


def test_vGeo_string_in_component_add():
    """Event.add accepts a GEO string and stores the parsed position."""
    event = Event()
    event.add("GEO", "37.386013;-122.082932")
    assert event["GEO"] == vGeo((37.386013, -122.082932))


def test_vRecur_raises_value_error_on_invalid_string():
    """A rule without any valid part or without FREQ raises ValueError."""
    with pytest.raises(ValueError):
        vRecur("DAILY")
    with pytest.raises(ValueError):
        vRecur("nonsense")


def test_vRecur_partial_rule_stays_parseable():
    """Rules with valid parts but no FREQ stay parseable (see RFC 7529)."""
    assert vRecur.from_ical("BYMONTH=10")["BYMONTH"] == [10]


def test_vRecur_empty_string_stays_empty():
    """An empty value does not raise."""
    assert dict(vRecur.from_ical("")) == {}


def test_vRecur_trailing_semicolon_stays_lenient():
    """A trailing semicolon is skipped, see issue #157."""
    assert vRecur.from_ical("FREQ=YEARLY;BYMONTH=11;BYDAY=1SU;")["FREQ"] == ["YEARLY"]


def test_vRecur_valid_string_in_component_add():
    """Event.add accepts an RRULE string."""
    event = Event()
    event.add("RRULE", "FREQ=DAILY;COUNT=2")
    assert event["RRULE"]["FREQ"] == ["DAILY"]


def test_vRecur_invalid_string_in_component_add():
    """Event.add raises for an invalid RRULE string."""
    event = Event()
    with pytest.raises(ValueError):
        event.add("RRULE", "DAILY")
