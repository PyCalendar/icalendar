""":rfc:`9073#section-7.3` Resource component."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from icalendar.attr import (
    description_property,
    geo_property,
    multi_language_text_property,
    single_string_enum_property,
    structured_data_property,
    styled_descriptions_property,
    uid_property,
)
from icalendar.cal.component import Component
from icalendar.enums import RESOURCE_TYPE

if TYPE_CHECKING:
    from icalendar.compatibility import Self


class Resource(Component):
    """A VRESOURCE calendar component from :rfc:`9073#section-7.3`.

    This component provides structured resource information for a calendar
    component. It may appear inside :class:`~icalendar.cal.event.Event`,
    :class:`~icalendar.cal.free_busy.FreeBusy`,
    :class:`~icalendar.cal.journal.Journal`,
    :class:`~icalendar.cal.participant.Participant`, or
    :class:`~icalendar.cal.todo.Todo` per :rfc:`9073#section-7.3`. Multiple
    instances are allowed.

    Example:

        .. code-block:: pycon

            >>> from icalendar import Resource, RESOURCE_TYPE
            >>> res = Resource.new(resource_name="Projector", resource_type=RESOURCE_TYPE.PROJECTOR)
            >>> res.resource_type
            <RESOURCE_TYPE.PROJECTOR: 'PROJECTOR'>
    """

    name = "VRESOURCE"
    singletons = ("DESCRIPTION", "GEO", "RESOURCE-TYPE", "UID")
    multiple = ("NAME",)

    resource_name = multi_language_text_property(
        "NAME",
        None,
        """The display name of this resource per :rfc:`7986#section-5.1`.

        NAME may appear multiple times with different ``LANGUAGE`` parameters.
        This accessor returns the value without a language tag, or the first
        value when all have language tags.

        Returns:
            The value of the NAME property when set, or ``None`` when absent.
        """,
    )

    description = description_property

    uid = uid_property

    resource_type = single_string_enum_property(
        "RESOURCE-TYPE",
        RESOURCE_TYPE,
        "",
        """The type of resource per :rfc:`9073#section-6.3`.

        IANA-registered values are defined in :rfc:`9073#section-11.2.2`:
        ``ROOM``, ``PROJECTOR``, ``REMOTE-CONFERENCE-AUDIO``, and
        ``REMOTE-CONFERENCE-VIDEO``.

        Returns:
            A :class:`~icalendar.enums.RESOURCE_TYPE` member for
            IANA-registered values, a plain :class:`str` for unknown values, or
            the empty string when absent.

        """,
        preserve_unknown=True,
    )

    geo = geo_property
    structured_data = structured_data_property
    styled_descriptions = styled_descriptions_property

    @classmethod
    def new(
        cls,
        /,
        description: str | None = None,
        resource_name: str | None = None,
        resource_type: RESOURCE_TYPE | str | None = None,
        uid: str | uuid.UUID | None = None,
    ) -> Self:
        """Create a new VRESOURCE component.

        Parameters:
            description: The :attr:`description` of the resource.
            resource_name: The :attr:`resource_name` of the resource.
            resource_type: The :attr:`resource_type` of the resource.
            uid: The :attr:`uid` of the resource. Generated automatically when not given.

        Returns:
            :class:`Resource`
        """
        resource: Self = super().new()
        resource.uid = uid if uid is not None else uuid.uuid4()
        resource.description = description
        resource.resource_name = resource_name
        resource.resource_type = resource_type
        return resource


__all__ = ["Resource"]
