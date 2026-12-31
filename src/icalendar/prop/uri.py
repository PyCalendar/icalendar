"""URI values from :rfc:`5545`."""

from typing import Any, ClassVar
from xml.etree.ElementTree import Element, SubElement

from icalendar.compatibility import Self
from icalendar.error import JCalParsingError
from icalendar.parser import Parameters
from icalendar.parser.xcal.base import XCalParser
from icalendar.parser.xcal.string import _to_valid_xml_string
from icalendar.parser.xcal.wrapper import from_xcal_wrapper
from icalendar.parser_tools import DEFAULT_ENCODING, to_unicode


class vUri(str):
    """URI value type per :rfc:`5545#section-3.3.13`.

    This value type is used to identify values that contain a uniform resource identifier (URI)
    type of reference to the property value.

    This value type might be used to reference binary information, for values that are large,
    or otherwise undesirable to include directly in the iCalendar object.

    Although :rfc:`3986` states that property values with this value type must follow its generic
    URI syntax, icalendar does not enforce this requirement.

    When a property parameter value is a URI value type, the URI must be specified as
    a quoted-string value.

    Parameters:
        value: Required. The URI value of the property.
        encoding: The encoding of the URI value. Defaults to
            :data:`~icalendar.parser_tools.DEFAULT_ENCODING`.
        params: The parameters for property.

    Returns:
        A new :class:`vUri` instance.

    Raises:
        ValueError: If the value contains CR or LF characters.

    Examples:
        The following is a URI for a network file:

        .. code-block:: ics

            http://example.com/my-report.txt

        Create a new :class:`vUri` instance from an iCalendar URI property,
        and display its value.

        .. code-block:: pycon

            >>> from icalendar.prop import vUri
            >>> uri = vUri.from_ical('http://example.com/my-report.txt')
            >>> uri
            vUri('http://example.com/my-report.txt')
            >>> uri.uri
            'http://example.com/my-report.txt'
    """

    default_value: ClassVar[str] = "URI"
    params: Parameters
    __slots__ = ("params",)

    def __new__(
        cls,
        value: str,
        encoding: str = DEFAULT_ENCODING,
        /,
        params: dict[str, Any] | None = None,
    ) -> Self:
        value = to_unicode(value, encoding=encoding)
        if "\r" in value or "\n" in value:
            raise ValueError(
                f"A URI value may not contain CR or LF characters: {value!r}"
            )
        self = super().__new__(cls, value)
        self.params = Parameters(params)
        return self

    def to_ical(self) -> bytes:
        """Return the URI encoded for iCalendar content.

        Returns:
            The encoded URI as bytes.
        """
        return self.encode(DEFAULT_ENCODING)

    @classmethod
    def from_ical(cls, ical: str | bytes) -> Self:
        try:
            return cls(ical)
        except Exception as e:
            raise ValueError(f"Expected , got: {ical}") from e

    @classmethod
    def examples(cls) -> list[Self]:
        """Examples of vUri."""
        return [cls("http://example.com/my-report.txt")]

    def to_jcal(self, name: str) -> list:
        """The jCal representation of this property according to :rfc:`7265`."""
        return [name, self.params.to_jcal(), self.VALUE.lower(), str(self)]

    @classmethod
    def from_jcal(cls, jcal_property: list) -> Self:
        """Parse jCal from :rfc:`7265`.

        Parameters:
            jcal_property: The jCal property to parse.

        Raises:
            ~icalendar.error.JCalParsingError: If the provided jCal is invalid.
        """
        JCalParsingError.validate_property(jcal_property, cls)
        return cls(
            jcal_property[3],
            params=Parameters.from_jcal_property(jcal_property),
        )

    @property
    def ical_value(self) -> str:
        """The URI."""
        return self.uri

    @property
    def uri(self) -> str:
        """The URI."""
        return str(self)

    def __repr__(self) -> str:
        """repr(self)

        :meta private:
        """
        return f"{self.__class__.__name__}({self.uri!r})"

    from icalendar.param import FMTTYPE, GAP, LABEL, LANGUAGE, LINKREL, RELTYPE, VALUE

    def to_xcal(self, element: Element) -> None:
        """Add the xCal representation of this property according to :rfc:`6321`."""
        self.params.to_xcal(element)
        element = SubElement(element, self.default_value.lower())
        element.text = _to_valid_xml_string(self)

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
        return cls(element.get_xsd_string(), params=params)


__all__ = ["vUri"]
