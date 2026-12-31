from xml.etree.ElementTree import ParseError

from hypothesis import given
from hypothesis import strategies as st

from icalendar import Calendar, Event
from icalendar.error import XCalParsingError


@given(st.binary())
def test_parse_xcal_and_catch_errors(data):
    """Test parsing of XCAL files with fuzzed binary data."""

    # Parse the calendar and only expect a clean exception
    try:
        calendars = Calendar.from_xcal(data)
    except (XCalParsingError, ParseError):
        # We consider it a valid outcome for fuzzed data.
        return
    # Example, get some attributes and check their types
    for calendar in calendars:
        for event in calendar.events:
            assert isinstance(event, Event)
            assert event.summary is None or isinstance(event.summary, str)
