from json import JSONDecodeError

from hypothesis import given
from hypothesis import strategies as st

from icalendar import Calendar, Event
from icalendar.error import JCalParsingError


@given(st.text())
def test_parse_jcal_and_catch_errors(data):
    """Test parsing of JCAL files with fuzzed text data."""

    # Parse the calendar and only expect a clean exception
    try:
        calendar = Calendar.from_jcal(data)
    except (JCalParsingError, JSONDecodeError):
        # We consider it a valid outcome for fuzzed data.
        return
    # Example, get some attributes and check their types
    for event in calendar.events:
        assert isinstance(event, Event)
        assert event.summary is None or isinstance(event.summary, str)
