r"""Parameter values must not emit control characters.

:rfc:`5545#section-3.2` defines a parameter value with the following grammar.

..  code-block:: text

    param-value   = paramtext / quoted-string
    paramtext     = *SAFE-CHAR
    quoted-string = DQUOTE *QSAFE-CHAR DQUOTE
    QSAFE-CHAR    = WSP / %x21 / %x23-7E / NON-US-ASCII
    ; Any character except CONTROL and DQUOTE
    SAFE-CHAR     = WSP / %x21 / %x23-2B / %x2D-39 / %x3C-7E
                  / NON-US-ASCII
    ; Any character except CONTROL, DQUOTE, ";", ":", ","

CONTROL is defined by the following grammar in :rfc:`5545#section-3.1`.

..  code-block:: text

    CONTROL       = %x00-08 / %x0A-1F / %x7F
    ; All the controls except HTAB

jCal, xCal and the Python API accept parameter values with CONTROL characters.
Serializing them used to emit the characters verbatim. A parser then rejects
the whole content line, so the property is dropped on the receiving side.
An attendee with such a name disappears from the event, for example.
:rfc:`6868` has escapes for line breaks only, so the other CONTROLs are
removed when the parameter is serialized.
"""

import pytest

from icalendar import Calendar, Event, vCalAddress
from icalendar.parser.parameter import param_value

#: Every CONTROL from :rfc:`5545#section-3.1`. The horizontal tab, ``%x09``,
#: is not a CONTROL. The line feed, ``%x0A``, and the carriage return,
#: ``%x0D``, are CONTROLs, but :rfc:`6868` escapes them as ``^n``.
FORBIDDEN_CONTROL_CHARS = [
    chr(control) for control in range(0x20) if control not in (0x09, 0x0A, 0x0D)
] + ["\x7f"]


@pytest.mark.parametrize("control", FORBIDDEN_CONTROL_CHARS)
def test_param_value_removes_control_characters(control):
    assert param_value(f"a{control}b") == "ab"


@pytest.mark.parametrize("control", FORBIDDEN_CONTROL_CHARS)
def test_param_value_removes_control_characters_from_lists(control):
    assert param_value([f"a{control}b", control, "c"]) == "ab,,c"


@pytest.mark.parametrize("control", FORBIDDEN_CONTROL_CHARS)
def test_param_value_removes_control_characters_from_quoted_values(control):
    assert param_value(f"a;{control}b") == '"a;b"'


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("tab\tinside", "tab\tinside"),
        ("line\nfeed", "line^nfeed"),
        ("carriage\rreturn", "carriage^nreturn"),
        ("both\r\nat once", "both^nat once"),
        ('quote"inside', "quote^'inside"),
        ("caret^inside", "caret^^inside"),
        ("non-US-ASCII café ☕", "non-US-ASCII café ☕"),
    ],
)
def test_allowed_characters_stay(value, expected):
    assert param_value(value) == expected


@pytest.mark.parametrize("control", FORBIDDEN_CONTROL_CHARS)
def test_attendee_with_control_in_cn_survives_round_trip(control):
    """An event created with the API keeps its attendee after a round trip."""
    event = Event()
    event.add("UID", "1")
    attendee = vCalAddress("mailto:mallory@example.com")
    attendee.params["CN"] = f"Mallory{control}"
    event.add("ATTENDEE", attendee)
    ics = event.to_ical()
    assert control.encode() not in ics
    parsed = Event.from_ical(ics)
    assert not parsed.errors
    assert parsed.attendees == [attendee]
    assert parsed.attendees[0].params["CN"] == "Mallory"


def test_jcal_attendees_survive_round_trip(calendars):
    """The attendees from the jCal file are all present after a round trip."""
    calendar = calendars["control_chars_in_parameter.jcal"]
    assert len(calendar.events[0].attendees) == 3
    ics = calendar.to_ical()
    assert b"\x7f" not in ics
    assert b"\x00" not in ics
    assert b"\x01" not in ics
    parsed = Calendar.from_ical(ics)
    assert not parsed.events[0].errors
    assert [a.params["CN"] for a in parsed.events[0].attendees] == [
        "Mallory",
        "Alice",
        "Bob",
    ]
    assert parsed["X-WR-CALNAME"].params["LANGUAGE"] == "en"


def test_xcal_attendees_survive_round_trip(calendars):
    """The attendees from the xCal file are all present after a round trip."""
    calendar = calendars["control_chars_in_parameter.xml"]
    assert len(calendar.events[0].attendees) == 2
    ics = calendar.to_ical()
    assert b"\x7f" not in ics
    parsed = Calendar.from_ical(ics)
    assert not parsed.events[0].errors
    assert [a.params["CN"] for a in parsed.events[0].attendees] == ["Mallory", "Bob"]


def test_parsing_a_control_character_still_records_an_error():
    """The parser keeps rejecting CONTROL characters in parameter values."""
    event = Event.from_ical(
        b"BEGIN:VEVENT\r\nATTENDEE;CN=Mallory\x7f:mailto:m@example.com\r\nEND:VEVENT\r\n"
    )
    assert event.errors
    assert not event.attendees
