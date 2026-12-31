"""TIME property type from :rfc:`5545#section-3.3.12`."""

import re
from datetime import UTC, datetime, time, tzinfo
from typing import Any, ClassVar
from xml.etree.ElementTree import Element, SubElement

from icalendar.compatibility import Self
from icalendar.error import ICalParsingError, JCalParsingError, XCalParsingError
from icalendar.parser import Parameters
from icalendar.parser.xcal.base import XCalParser
from icalendar.parser.xcal.match import XCalRegexMatcher
from icalendar.parser.xcal.wrapper import from_xcal_wrapper
from icalendar.timezone import tzp
from icalendar.timezone.tzid import is_utc

from .base import TimeBase

TIME_JCAL_REGEX = re.compile(
    r"^(?P<hour>[0-9]{2}):(?P<minute>[0-9]{2}):(?P<second>[0-9]{2})(?P<utc>Z)?\Z"
)

XCAL_TIME_REGEX = XCalRegexMatcher(
    TIME_JCAL_REGEX,
    "Expected time format HH:MM:SS or HH:MM:SSZ",
)


class vTime(TimeBase):
    """TIME value type from :rfc:`5545#section-3.3.12`.

    This value type is used to identify values that contain a time of day.

    If the property permits, multiple time values are specified by a comma-separated
    list of values. No additional content value encoding, such as BACKSLASH character
    encoding per :rfc:`5545#section-3.3.11`, is defined for this value type.

    The TIME value type is used to identify values that contain a time of day.
    The format is based on the `ISO.8601.2004
    <https://datatracker.ietf.org/doc/html/rfc5545#ref-ISO.8601.2004>`__
    complete representation, basic format for a time of day. The text format
    consists of a two-digit, 24-hour of the day (``00``-``23``), two-digit
    minute in the hour (``00``-``59``), and two-digit seconds in the minute
    (``00``-``60``). The seconds value of ``60`` must only be used to account
    for positive leap seconds. Fractions of a second are not supported by this
    format.

    In parallel to the :rfc:`DATE-TIME <5545#section-3.3.5>` definition, the
    TIME value type expresses time values in three forms.

    #.  Local time. The following represents 11:00 PM.

        ..  code-block:: text

            230000

    #.  UTC time. The following represents 07:00 AM UTC.

        ..  code-block:: text

            070000Z

    #.  Local time and time zone reference.  The following represents 01:30 PM
        in New York City.

        ..  code-block:: text

            TZID=America/New_York:133000

    The form of time with UTC offset must not be used. For example, the
    following is not valid for a time value:

    ..  code-block:: ics

        230000-0800        ;Invalid time format

    Parameters:
        *args: Positional arguments.
        params: Property parameters.

    Returns:
        A :class:`vTime` instance.

    Raises:
        ValueError: If the positional arguments are not a :class:`~datetime.time` or
            :class:`~datetime.datetime`.

    Example:
        Create and display a :class:`vTime` instance.

        ..  code-block:: pycon

            >>> from icalendar import vTime
            >>> vTime(8, 30)
            vTime(08:30:00, Parameters({}))
            >>> vTime.from_ical("133000Z")
            datetime.time(13, 30, tzinfo=ZoneInfo(key='UTC'))

        The following represents 8:30 AM in New York in winter,
        five hours behind UTC, in each of the three formats.

        ..  code-block:: ics

            083000
            133000Z
            TZID=America/New_York:083000
    """

    default_value: ClassVar[str] = "TIME"
    params: Parameters

    def __init__(self, *args: Any, params: dict[str, Any] | None = None) -> None:
        if len(args) == 1:
            if not isinstance(args[0], (time, datetime)):
                raise ValueError(f"Expected a datetime.time, got: {args[0]}")
            self.dt = args[0]
        else:
            self.dt = time(*args)
        self.params = Parameters(params or {})
        self.params.update_tzid_from(self.dt)

    def to_ical(self):
        value = self.dt.strftime("%H%M%S")
        if self.is_utc():
            value += "Z"
        return value

    def is_utc(self) -> bool:
        """Whether this time is UTC."""
        return self.params.is_utc() or is_utc(self.dt)

    @property
    def ical_value(self) -> time:
        """Return the time of day as a :class:`datetime.time`.

        .. seealso::

            :rfc:`5545#section-3.3.12` for the TIME value type.

        """
        return self.dt

    @staticmethod
    def from_ical(ical: str, timezone: str | tzinfo | None = None) -> time:
        """Convert an ical string into a time.

        This parses the time forms defined in :rfc:`5545#section-3.3.12`:

        -   Local time (floating)
        -   UTC time
        -   Local time with time zone reference

        Returns:
            A :class:`datetime.time` object representing the parsed time, with
            timezone information if applicable.

        Raises:
            ~icalendar.error.ICalParsingError: If the time cannot be parsed.
        """
        tzinfo = None
        if isinstance(timezone, str):
            tzinfo = tzp.timezone(timezone)
        elif timezone is not None:
            tzinfo = timezone

        if isinstance(ical, bytes):
            ical = ical.decode()

        original_ical = ical

        # Extract the value part if parameters are present per
        # https://datatracker.ietf.org/doc/html/rfc5545.html#section-3.3.5
        # Form #3: TZID=America/New_York:083000
        ical = ical.rpartition(":")[2]

        if utc := ical.endswith("Z"):
            ical = ical[:-1]

        # time = time-hour time-minute time-second [time-utc], six digits,
        # per https://datatracker.ietf.org/doc/html/rfc5545#section-3.3.12
        if len(ical) != 6 or not ical.isascii() or not ical.isdigit():
            raise ICalParsingError(
                "Expected time",
                value=original_ical,
            )

        try:
            result = time(int(ical[:2]), int(ical[2:4]), int(ical[4:6]))
        except Exception as e:
            raise ICalParsingError(
                "Expected time",
                value=original_ical,
            ) from e

        if tzinfo:
            return tzp.localize(result, tzinfo)

        if utc:
            return tzp.localize_utc(result)

        return result

    @classmethod
    def examples(cls) -> list[Self]:
        """Examples of vTime."""
        return [cls(time(12, 30))]

    from icalendar.param import VALUE

    def to_jcal(self, name: str) -> list:
        """The jCal representation of this property according to :rfc:`7265`."""
        value = self.dt.strftime("%H:%M:%S")
        if self.is_utc():
            value += "Z"
        return [name, self.params.to_jcal(exclude_utc=True), self.VALUE.lower(), value]

    @classmethod
    def parse_jcal_value(cls, jcal: str) -> time:
        """Parse a jCal string to a :class:`datetime.time`.

        Raises:
            ~icalendar.error.JCalParsingError: If it can't parse a time.
        """
        JCalParsingError.validate_value_type(jcal, str, cls)
        match = TIME_JCAL_REGEX.match(jcal)
        if match is None:
            raise JCalParsingError("Cannot parse time.", cls, value=jcal)
        hour = int(match.group("hour"))
        minute = int(match.group("minute"))
        second = int(match.group("second"))
        utc = bool(match.group("utc"))
        return time(hour, minute, second, tzinfo=UTC if utc else None)

    @classmethod
    def from_jcal(cls, jcal_property: list) -> Self:
        """Parse jCal from :rfc:`7265`.

        Parameters:
            jcal_property: The jCal property to parse.

        Raises:
            ~icalendar.error.JCalParsingError: If the provided jCal is invalid.
        """
        JCalParsingError.validate_property(jcal_property, cls)
        params = Parameters.from_jcal_property(jcal_property)
        with JCalParsingError.reraise_with_path_added(3):
            value = cls.parse_jcal_value(jcal_property[3])
        if params.tzid:
            value = tzp.localize(value, params.tzid)
        return cls(
            value,
            params=params,
        )

    def to_xcal(self, element: Element) -> None:
        """The xCal representation of this property according to :rfc:`6321`."""
        self.params.to_xcal(element)
        element = SubElement(element, self.default_value.lower())
        text = self.dt.strftime("%H:%M:%S")
        if is_utc(self.dt):
            text += "Z"
        element.text = text

    @classmethod
    @from_xcal_wrapper
    def from_xcal(cls, parser: XCalParser, params: Parameters) -> Self:
        """Parse xCal according to :rfc:`6321`.

        Parameters:
            parser: Required. The xCal to parse or a parser.
            params: Required. The parameters of the xCal element.

        Raises:
            ~error.XCalParsingError: If the provided xCal is invalid.
        """
        element = parser.parse_tag(cls.default_value)
        hour, minute, second, utc = XCAL_TIME_REGEX.groups(element)
        if second == "60":
            # This is wrong but we have no way to represent this
            second = 59
        try:
            dt = time(int(hour), int(minute), int(second))
        except ValueError as e:
            raise XCalParsingError(
                "Time is out of range", element.get_xsd_token(), element
            ) from e
        tzid = params.tzid
        if utc:
            if tzid:
                raise XCalParsingError(f"Cannot mix {tzid} with UTC", None, element)
            dt = tzp.localize_utc(dt)
        elif tzid:
            dt = tzp.localize(dt, tzid)
        return cls(dt, params=params)


__all__ = ["vTime"]
