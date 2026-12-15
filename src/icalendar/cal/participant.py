""":rfc:`9073#section-7.1` PARTICIPANT component."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from icalendar.attr import (
    description_property,
    locations_property,
    resources_property,
    single_string_enum_property,
    single_string_property,
    summary_property,
    uid_property,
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

    Example:

        .. code-block:: pycon

            >>> from icalendar import Participant, PARTICIPANT_TYPE
            >>> p = Participant.new(participant_type=PARTICIPANT_TYPE.ACTIVE)
            >>> p.participant_type
            <PARTICIPANT_TYPE.ACTIVE: 'ACTIVE'>
    """

    name = "PARTICIPANT"
    singletons = (
        "PARTICIPANT-TYPE",
        "CALENDAR-ADDRESS",
        "DESCRIPTION",
        "SUMMARY",
        "UID",
    )
    participant_type = single_string_enum_property(
        "PARTICIPANT-TYPE",
        PARTICIPANT_TYPE,
        "",
        """The type of participant per :rfc:`9073#section-6.2`.

        Returns a :class:`~icalendar.enums.PARTICIPANT_TYPE` member for
        IANA-registered values, a plain :class:`str` for unknown values,
        or the empty string when absent.

        The IANA-registered values from :rfc:`9073#section-11.2.1` are
        ACTIVE, INACTIVE, SPONSOR, CONTACT, BOOKING-CONTACT,
        EMERGENCY-CONTACT, PUBLICITY-CONTACT, PLANNER-CONTACT,
        PERFORMER, SPEAKER.
        """,
        preserve_unknown=True,
    )

    calendar_address = single_string_property(
        "CALENDAR-ADDRESS",
        """The scheduling address for this participant per :rfc:`9073#section-6.4`.

        Returns:
            The value as a :class:`~icalendar.prop.cal_address.vCalAddress` instance,
            or the empty string when absent.
        """,
    )

    uid = uid_property
    summary = summary_property
    description = description_property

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
            summary: The :attr:`summary` of the participant.
            uid: The :attr:`uid` of the participant. Generated automatically when not given.

        Returns:
            :class:`Participant`
        """
        participant: Self = super().new()
        participant.uid = uid if uid is not None else uuid.uuid4()
        participant.calendar_address = calendar_address
        participant.description = description
        participant.participant_type = participant_type
        participant.summary = summary
        return participant

    locations = locations_property
    resources = resources_property


__all__ = ["Participant"]
