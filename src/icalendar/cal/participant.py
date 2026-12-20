""":rfc:`9073#section-7.1` PARTICIPANT component."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from icalendar.attr import (
    calendar_address_property,
    description_property,
    geo_property,
    locations_property,
    priority_property,
    resources_property,
    single_string_enum_property,
    status_property,
    structured_data_property,
    styled_descriptions_property,
    summary_property,
    uid_property,
    url_property,
)
from icalendar.cal.component import Component
from icalendar.enums import PARTICIPANT_TYPE

if TYPE_CHECKING:
    from icalendar.compatibility import Self


class Participant(Component):
    """A PARTICIPANT calendar component from :rfc:`9073#section-7.1`.

    This component provides structured participant information for a calendar
    component. It may appear as follows per :rfc:`9073#section-7.1`.

    -   :attr:`Event.participants <icalendar.cal.event.Event.participants>`
    -   :attr:`FreeBusy.participants <icalendar.cal.free_busy.FreeBusy.participants>`
    -   :attr:`Journal.participants <icalendar.cal.journal.Journal.participants>`
    -   :attr:`Todo.participants <icalendar.cal.todo.Todo.participants>`

    Multiple instances are allowed.

    Per :rfc:`9073#section-7.1`, ``UID`` and ``PARTICIPANT-TYPE`` are required
    properties. icalendar does not enforce required properties at parse or
    creation time, consistent with how other components behave.

    Example:

        .. code-block:: pycon

            >>> from icalendar import Participant, PARTICIPANT_TYPE
            >>> p = Participant.new(participant_type=PARTICIPANT_TYPE.ACTIVE)
            >>> p.participant_type
            <PARTICIPANT_TYPE.ACTIVE: 'ACTIVE'>
    """

    name = "PARTICIPANT"
    singletons = (
        "CALENDAR-ADDRESS",
        "CREATED",
        "DESCRIPTION",
        "GEO",
        "LAST-MODIFIED",
        "PARTICIPANT-TYPE",
        "PRIORITY",
        "STATUS",
        "SUMMARY",
        "UID",
        "URL",
    )
    locations = locations_property
    resources = resources_property

    participant_type = single_string_enum_property(
        "PARTICIPANT-TYPE",
        PARTICIPANT_TYPE,
        "",
        """The type of participant per :rfc:`9073#section-6.2`.

        Returns a :class:`~icalendar.enums.PARTICIPANT_TYPE` member for
        IANA-registered values, a plain :class:`str` for unknown values,
        or the empty string when absent. See :class:`~icalendar.enums.PARTICIPANT_TYPE`
        for the registered values.
        """,
        preserve_unknown=True,
    )

    calendar_address = calendar_address_property

    uid = uid_property
    summary = summary_property
    description = description_property
    geo = geo_property
    priority = priority_property
    status = status_property
    url = url_property
    structured_data = structured_data_property
    styled_descriptions = styled_descriptions_property

    @classmethod
    def new(
        cls,
        /,
        calendar_address: str | None = None,
        description: str | None = None,
        participant_type: PARTICIPANT_TYPE | str | None = None,
        summary: str | None = None,
        uid: str | uuid.UUID | None = None,
    ) -> Self:
        """Create a new PARTICIPANT component.

        Parameters:
            calendar_address: The :attr:`calendar_address` of the participant.
            description: The :attr:`description` of the participant.
            participant_type: The :attr:`participant_type` of the participant.
                Required per :rfc:`9073#section-6.4`.
            summary: The :attr:`summary` of the participant.
            uid: The :attr:`uid` of the participant. Generated automatically when not given.

        Returns:
            :class:`Participant`

        Raises:
            TypeError: When ``participant_type`` is not provided.
        """
        if participant_type is None:
            raise TypeError("participant_type is required")
        participant: Self = super().new()
        participant.uid = uid if uid is not None else uuid.uuid4()
        participant.calendar_address = calendar_address
        participant.description = description
        participant.participant_type = participant_type
        participant.summary = summary
        return participant


__all__ = ["Participant"]
