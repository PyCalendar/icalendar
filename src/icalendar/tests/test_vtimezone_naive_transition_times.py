"""Transition times of a VTIMEZONE must be naive.

:meth:`icalendar.Timezone.get_transitions` returns the transition times that the
pytz provider stores in ``DstTzInfo._utc_transition_times``. pytz requires naive
datetimes there, so a VTIMEZONE whose STANDARD/DAYLIGHT ``DTSTART`` or ``RDATE``
carries a UTC "Z" suffix — non-standard inside a VTIMEZONE, but written by
clients such as Thunderbird when it imports airline ``.ics`` attachments — used
to leak tz-aware values into pytz. ``DstTzInfo.localize()`` then raised

    TypeError: can't compare offset-naive and offset-aware datetimes

which ``vDatetime.from_ical`` relabelled as ``Wrong datetime format`` on a
perfectly valid value. The parser replaced ``DTSTART``/``DTEND`` with
:class:`~icalendar.prop.vBroken` properties and recorded the errors in
:attr:`~icalendar.cal.Component.errors`, so the event had no usable start time.

RFC 5545 does not allow a UTC value inside a timezone component, so there is no
correct local time to derive from it: the digits are read as the local time and
the offset is ignored, which is what dateutil's ``tzical`` does for the zoneinfo
provider, so both providers read such a file the same way.
"""

from datetime import datetime, timedelta, timezone

from icalendar import Calendar

# A fixed-offset VTIMEZONE with a UTC "Z" suffix on DTSTART, as written by
# Thunderbird for British Airways bookings: the TZID is synthetic and the
# offsets never change.
FIXED_OFFSET_CALENDAR = """BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//icalendar//test//EN
BEGIN:VTIMEZONE
TZID:LHR1761440400000
BEGIN:STANDARD
TZOFFSETTO:+0000
TZOFFSETFROM:+0000
DTSTART:20251026T010000Z
END:STANDARD
END:VTIMEZONE
BEGIN:VEVENT
UID:flight@example.com
DTSTAMP:20251026T150650Z
SUMMARY:LHR - AUS Flight BA0191
DTSTART;TZID=LHR1761440400000:20251116T121000
DTEND;TZID=LHR1761440400000:20251116T165000
END:VEVENT
END:VCALENDAR
"""

# The usual shape: recurring DAYLIGHT/STANDARD components, naive DTSTARTs.
RRULE_CALENDAR = """BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//icalendar//test//EN
BEGIN:VTIMEZONE
TZID:Custom/New_York
BEGIN:DAYLIGHT
TZOFFSETFROM:-0500
TZOFFSETTO:-0400
TZNAME:EDT
DTSTART:19700308T070000
RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=2SU
END:DAYLIGHT
BEGIN:STANDARD
TZOFFSETFROM:-0400
TZOFFSETTO:-0500
TZNAME:EST
DTSTART:19701101T060000
RRULE:FREQ=YEARLY;BYMONTH=11;BYDAY=1SU
END:STANDARD
END:VTIMEZONE
BEGIN:VEVENT
UID:meeting@example.com
DTSTAMP:20251026T150650Z
SUMMARY:Meeting
DTSTART;TZID=Custom/New_York:20251116T121000
DTEND;TZID=Custom/New_York:20251116T135000
END:VEVENT
END:VCALENDAR
"""

# The same timezone as RRULE_CALENDAR with a UTC "Z" suffix on the transition
# times: the suffix changes nothing, the digits are the local time.
Z_SUFFIX_RRULE_CALENDAR = """BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//icalendar//test//EN
BEGIN:VTIMEZONE
TZID:Custom/New_York
BEGIN:DAYLIGHT
TZOFFSETFROM:-0500
TZOFFSETTO:-0400
TZNAME:EDT
DTSTART:19700308T070000Z
RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=2SU
END:DAYLIGHT
BEGIN:STANDARD
TZOFFSETFROM:-0400
TZOFFSETTO:-0500
TZNAME:EST
DTSTART:19701101T060000Z
RRULE:FREQ=YEARLY;BYMONTH=11;BYDAY=1SU
END:STANDARD
END:VTIMEZONE
END:VCALENDAR
"""

# A single transition with a non-zero TZOFFSETFROM plus an RDATE that carries a
# "Z" as well.
Z_SUFFIX_OFFSET_CALENDAR = """BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//icalendar//test//EN
BEGIN:VTIMEZONE
TZID:Custom/London
BEGIN:STANDARD
TZOFFSETFROM:+0100
TZOFFSETTO:+0000
TZNAME:GMT
DTSTART:20251026T010000Z
RDATE:20261025T010000Z
END:STANDARD
END:VTIMEZONE
END:VCALENDAR
"""


def test_get_transitions_are_naive_with_utc_dtstart():
    """A Z-suffixed VTIMEZONE DTSTART must not leak tz-aware transition times."""
    calendar = Calendar.from_ical(FIXED_OFFSET_CALENDAR)
    transition_times, _transition_info = calendar.timezones[0].get_transitions()

    assert transition_times == [datetime(2025, 10, 26, 1, 0)]
    assert all(transtime.tzinfo is None for transtime in transition_times)


def test_get_transitions_are_naive_with_rrule():
    """RRULE-based transitions stay naive and keep their UTC arithmetic."""
    calendar = Calendar.from_ical(RRULE_CALENDAR)
    transition_times, transition_info = calendar.timezones[0].get_transitions()

    assert all(transtime.tzinfo is None for transtime in transition_times)
    # 1970-03-08T07:00 local, TZOFFSETFROM -05:00 -> 12:00 UTC
    assert transition_times[0] == datetime(1970, 3, 8, 12, 0)
    # 1970-11-01T06:00 local, TZOFFSETFROM -04:00 -> 10:00 UTC
    assert transition_times[1] == datetime(1970, 11, 1, 10, 0)
    assert [info[0] for info in transition_info][:2] == [
        timedelta(hours=-4),
        timedelta(hours=-5),
    ]


def test_z_suffixed_transitions_equal_the_naive_ones():
    """The offset of a Z-suffixed DTSTART is ignored, the digits are the time."""
    naive = Calendar.from_ical(RRULE_CALENDAR).timezones[0].get_transitions()
    with_z = Calendar.from_ical(Z_SUFFIX_RRULE_CALENDAR).timezones[0].get_transitions()

    assert with_z == naive


def test_z_suffixed_rdate_is_naive_too():
    """A Z-suffixed RDATE is stripped like a DTSTART."""
    calendar = Calendar.from_ical(Z_SUFFIX_OFFSET_CALENDAR)
    transition_times, transition_info = calendar.timezones[0].get_transitions()

    # the digits are the local time, so TZOFFSETFROM +01:00 makes them 00:00 UTC
    assert transition_times == [
        datetime(2025, 10, 26, 0, 0),
        datetime(2026, 10, 25, 0, 0),
    ]
    assert all(transtime.tzinfo is None for transtime in transition_times)
    assert [info[0] for info in transition_info] == [timedelta(0), timedelta(0)]


def test_event_in_inline_vtimezone_is_parsable(tzp):
    """An event using an inline, synthetic TZID keeps its DTSTART and DTEND.

    This runs under both timezone providers: the pytz provider builds the
    timezone from ``get_transitions()`` and is the one that used to fail.
    """
    calendar = Calendar.from_ical(FIXED_OFFSET_CALENDAR)
    event = calendar.events[0]

    assert not event.errors
    assert event["DTSTART"].dt == datetime(2025, 11, 16, 12, 10, tzinfo=timezone.utc)
    assert event["DTEND"].dt == datetime(2025, 11, 16, 16, 50, tzinfo=timezone.utc)


Z_LOCAL_TIMES = [
    # around the 2025 transitions of the calendars above: a shifted transition
    # shows up as a different offset at these local times
    datetime(2025, 3, 9, 0, 30),
    datetime(2025, 3, 9, 3, 0),
    datetime(2025, 3, 9, 6, 30),
    datetime(2025, 11, 2, 1, 30),
    datetime(2025, 12, 1, 12, 0),
]


def test_z_suffix_does_not_change_the_timezone(tzp):
    """A Z suffix must not change the zone that a provider builds.

    Both providers are checked, because the pytz provider builds its zone from
    ``get_transitions()`` while the zoneinfo provider lets dateutil's ``tzical``
    read the component, and those two paths drift apart by the size of the
    offset when the suffix is read as a UTC instant. The comparison is against
    the same VTIMEZONE with naive transition times: pytz and ``tzical`` always
    disagree in the hour that a naive transition wall time falls into, so
    comparing the providers with each other would fail for conformant input too.
    """
    naive = Calendar.from_ical(RRULE_CALENDAR).timezones[0]
    with_z = Calendar.from_ical(Z_SUFFIX_RRULE_CALENDAR).timezones[0]
    naive_tz = tzp.create_timezone(naive)
    z_tz = tzp.create_timezone(with_z)

    for local in Z_LOCAL_TIMES:
        assert tzp.localize(local, z_tz).utcoffset() == (
            tzp.localize(local, naive_tz).utcoffset()
        ), local
