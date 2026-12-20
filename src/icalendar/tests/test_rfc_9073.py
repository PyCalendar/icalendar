"""Test RFC 9073 Event Publishing Extensions to iCalendar.

See https://www.rfc-editor.org/rfc/rfc9073
and also https://github.com/PyCalendar/icalendar/issues/656
"""

import pytest

from icalendar import (
    PARTICIPANT_TYPE,
    PROXIMITY,
    RELTYPE,
    RESOURCE_TYPE,
    Calendar,
    Event,
    Journal,
    Location,
    Participant,
    Resource,
    Todo,
    vBinary,
    vCalAddress,
    vText,
    vUri,
)
from icalendar.prop.geo import vGeo


def test_reltype_snooze():
    """RELTYPE.SNOOZE is defined per :rfc:`9074#section-7.1`."""
    assert RELTYPE.SNOOZE == "SNOOZE"


@pytest.mark.parametrize(
    ("prop_cls", "value"),
    [
        (vCalAddress, "mailto:speaker@example.com"),
        (vUri, "https://example.com/cal"),
    ],
)
def test_order_parameter_on_prop_types(prop_cls, value):
    """ORDER parameter is accessible on multi-instance property types per :rfc:`9073#section-5.1`."""
    prop = prop_cls(value)
    prop.ORDER = 1
    assert prop.ORDER == 1


def test_order_default_is_none():
    """ORDER returns None when absent, meaning the property is unordered per :rfc:`9073#section-5.1`."""
    prop = vText("test")
    assert prop.ORDER is None


@pytest.mark.parametrize(
    ("prop_cls", "value"),
    [
        (vCalAddress, "mailto:speaker@example.com"),
        (vUri, "https://example.com/cal"),
    ],
)
def test_derived_parameter_on_prop_types(prop_cls, value):
    """DERIVED parameter is accessible on multi-instance property types per :rfc:`9073#section-5.3`."""
    prop = prop_cls(value)
    prop.DERIVED = True
    assert prop.DERIVED is True


def test_order_validation():
    """ORDER parameter rejects values less than 1 per :rfc:`9073#section-5.1`."""
    t = vText("test")
    with pytest.raises((ValueError, TypeError)):
        t.ORDER = 0


def test_event_participants_accessor(events):
    """Event.participants returns typed Participant instances per :rfc:`9073#section-7.1`."""
    event = events.rfc_9073_participant
    assert len(event.participants) == 1
    p = event.participants[0]
    assert isinstance(p, Participant)
    assert p.participant_type == PARTICIPANT_TYPE.ACTIVE


def test_event_locations_accessor(events):
    """Event.locations returns typed Location instances per :rfc:`9073#section-7.2`."""
    event = events.rfc_9073_vlocation
    assert len(event.locations) == 1
    loc = event.locations[0]
    assert isinstance(loc, Location)
    assert loc.location_name == "Hydrogen Line Hackerspace Observatory"


def test_event_resources_accessor(events):
    """Event.resources returns typed Resource instances per :rfc:`9073#section-7.3`."""
    event = events.rfc_9073_vresource
    assert len(event.resources) == 1
    res = event.resources[0]
    assert isinstance(res, Resource)
    assert "Projector" in res.resource_name
    assert res.resource_type == RESOURCE_TYPE.PROJECTOR


def test_participant_type_accessor(events):
    """Participant.participant_type returns PARTICIPANT_TYPE enum per :rfc:`9073#section-6.2`."""
    p = events.rfc_9073_participant.participants[0]
    assert p.participant_type == PARTICIPANT_TYPE.ACTIVE


def test_participant_calendar_address(events):
    """Participant.calendar_address returns vCalAddress per :rfc:`9073#section-6.4`."""
    p = events.rfc_9073_participant.participants[0]
    assert isinstance(p.calendar_address, vCalAddress)
    assert "guido@pycon.example.com" in str(p.calendar_address)


def test_location_in_participant(events):
    """VLOCATION nested inside PARTICIPANT is parsed per :rfc:`9073#section-7.1`."""
    p = events.rfc_9073_participant.participants[0]
    assert len(p.locations) == 1
    loc = p.locations[0]
    assert isinstance(loc, Location)
    assert loc.location_name == "Main Stage (The Big One)"


def test_event_locations_excludes_participant_locations(events):
    """Event.locations returns only direct VLOCATION children, not those inside PARTICIPANT.

    :rfc:`9073#section-7.2` defines VLOCATION as a property of the event itself.
    A VLOCATION inside a PARTICIPANT describes the participant's location, not
    the event's.
    """
    event = events.rfc_9073_participant
    # This event has one VLOCATION inside its PARTICIPANT, but no direct VLOCATION.
    assert len(event.locations) == 0


def test_location_name_accessor(events):
    """Location.location_name returns the NAME property per :rfc:`9073#section-7.2`."""
    loc = events.rfc_9073_vlocation.locations[0]
    assert loc.location_name == "Hydrogen Line Hackerspace Observatory"


def test_resource_type_accessor(events):
    """Resource.resource_type returns RESOURCE_TYPE enum per :rfc:`9073#section-7.3`."""
    res = events.rfc_9073_vresource.resources[0]
    assert res.resource_type == RESOURCE_TYPE.PROJECTOR


def test_alarm_proximity_typed(events):
    """Alarm.proximity returns PROXIMITY enum per :rfc:`9074#section-8.1`."""
    alarm = events.rfc_9074_example_proximity.subcomponents[0]
    assert alarm.proximity == PROXIMITY.DEPART


def test_location_in_alarm_registered(events):
    """VLOCATION inside VALARM parses as a Location instance per :rfc:`9074#section-8`."""
    alarm = events.rfc_9074_example_proximity.subcomponents[0]
    loc = alarm.subcomponents[0]
    assert isinstance(loc, Location)
    assert loc.location_name == "Office"


def test_order_round_trip(events):
    """ORDER parameter round-trips through parse and serialize per :rfc:`9073#section-5.1`."""
    event = events.rfc_9073_order_parameter
    cal = Calendar()
    cal.add_component(event)
    reparsed = Calendar.from_ical(cal.to_ical())
    revent = reparsed.events[0]
    cats = revent.get("CATEGORIES")
    if isinstance(cats, list):
        orders = [int(c.params["ORDER"]) for c in cats if "ORDER" in c.params]
    else:
        orders = [int(cats.params["ORDER"])] if cats and "ORDER" in cats.params else []
    assert 1 in orders
    assert 2 in orders


def test_derived_round_trip():
    """DERIVED parameter round-trips through parse and serialize per :rfc:`9073#section-5.3`."""
    event = Event()
    addr = vCalAddress("mailto:speaker@example.com")
    addr.DERIVED = True
    event.add("ATTENDEE", addr)
    cal = Calendar()
    cal.add_component(event)
    reparsed = Calendar.from_ical(cal.to_ical())
    attendee = reparsed.events[0].get("ATTENDEE")
    assert attendee.params.get("DERIVED") == "TRUE"


def test_participant_type_enum_values():
    """PARTICIPANT_TYPE enum has all IANA-registered values from :rfc:`9073#section-11.2.1`."""
    assert PARTICIPANT_TYPE.ACTIVE == "ACTIVE"
    assert PARTICIPANT_TYPE.INACTIVE == "INACTIVE"
    assert PARTICIPANT_TYPE.SPONSOR == "SPONSOR"
    assert PARTICIPANT_TYPE.CONTACT == "CONTACT"
    assert PARTICIPANT_TYPE.BOOKING_CONTACT == "BOOKING-CONTACT"
    assert PARTICIPANT_TYPE.EMERGENCY_CONTACT == "EMERGENCY-CONTACT"
    assert PARTICIPANT_TYPE.PUBLICITY_CONTACT == "PUBLICITY-CONTACT"
    assert PARTICIPANT_TYPE.PLANNER_CONTACT == "PLANNER-CONTACT"
    assert PARTICIPANT_TYPE.PERFORMER == "PERFORMER"
    assert PARTICIPANT_TYPE.SPEAKER == "SPEAKER"


def test_resource_type_enum_values():
    """RESOURCE_TYPE enum has all IANA-registered values from :rfc:`9073#section-11.2.2`."""
    assert RESOURCE_TYPE.ROOM == "ROOM"
    assert RESOURCE_TYPE.PROJECTOR == "PROJECTOR"
    assert RESOURCE_TYPE.REMOTE_CONFERENCE_AUDIO == "REMOTE-CONFERENCE-AUDIO"
    assert RESOURCE_TYPE.REMOTE_CONFERENCE_VIDEO == "REMOTE-CONFERENCE-VIDEO"


def test_styled_descriptions_parsed(events):
    """Event.styled_descriptions returns vText values per :rfc:`9073#section-6.5`."""
    event = events.rfc_9073_styled_description
    descs = event.styled_descriptions
    assert len(descs) == 1
    assert isinstance(descs[0], vText)
    assert "free lunch" in str(descs[0])


def test_styled_descriptions_roundtrip():
    """STYLED-DESCRIPTION round-trips through parse and serialize per :rfc:`9073#section-6.5`."""
    event = Event()
    event.add("UID", "roundtrip-styled@example.com")
    html = vText("<p>Hello <b>world</b></p>")
    html.params["FMTTYPE"] = "text/html"
    event.styled_descriptions = [html]
    cal = Calendar()
    cal.add_component(event)
    reparsed = Calendar.from_ical(cal.to_ical())
    result = reparsed.events[0].styled_descriptions
    assert len(result) == 1
    assert "Hello" in str(result[0])
    assert result[0].params.get("FMTTYPE") == "text/html"


@pytest.mark.parametrize(
    ("component", "kwargs"),
    [
        (Participant, {"participant_type": PARTICIPANT_TYPE.ACTIVE}),
        (Location, {"name": "Conference Room A"}),
        (Resource, {"resource_name": "Projector"}),
    ],
)
def test_styled_descriptions_on_component(component, kwargs):
    """styled_descriptions is accessible on RFC 9073 sub-components per :rfc:`9073#section-6.5`."""
    comp = component.new(**kwargs)
    comp.styled_descriptions = "<p>Some description</p>"
    assert len(comp.styled_descriptions) == 1
    assert isinstance(comp.styled_descriptions[0], vText)


def test_structured_data_parsed(events):
    """Event.structured_data returns values per :rfc:`9073#section-6.6`."""
    event = events.rfc_9073_structured_data
    data = event.structured_data
    assert len(data) == 1
    assert isinstance(data[0], vUri)
    assert "talk.jsonld" in str(data[0])


def test_structured_data_roundtrip():
    """STRUCTURED-DATA round-trips through parse and serialize per :rfc:`9073#section-6.6`."""
    uri = vUri("https://example.org/data.jsonld")
    uri.params["FMTTYPE"] = "application/ld+json"
    event = Event.new(summary="Roundtrip test")
    event.structured_data = [uri]
    reparsed = Calendar.from_ical(Calendar.new(subcomponents=[event]).to_ical())
    result = reparsed.events[0].structured_data
    assert len(result) == 1
    assert "data.jsonld" in str(result[0])
    assert result[0].params.get("FMTTYPE") == "application/ld+json"


@pytest.mark.parametrize("component_cls", [Event, Todo, Journal])
def test_structured_data_on_component(component_cls):
    """structured_data is accessible on Event, Todo, and Journal per :rfc:`9073#section-6.6`."""
    comp = component_cls.new(summary="Structured data test")
    comp.structured_data = "https://schema.org/Event"
    assert len(comp.structured_data) == 1
    assert isinstance(comp.structured_data[0], vText)


def test_location_name_multi_language(events):
    """VLOCATION.NAME supports multiple LANGUAGE params per :rfc:`7986#section-5.1`."""
    event = events.rfc_9073_location_multilang
    loc = event.locations[0]
    names = loc.get("NAME")
    if not isinstance(names, list):
        names = [names]
    langs = {n.params.get("LANGUAGE") for n in names}
    assert "en" in langs
    assert "es" in langs
    values = [str(n) for n in names]
    assert any("Hydrogen" in v for v in values)
    assert any("Hidrogeno" in v for v in values)


def test_geo_setter_accepts_tuple():
    """geo setter accepts a (lat, lon) tuple per :rfc:`5545#section-3.8.1.6`."""
    loc = Location.new(name="Test")
    loc.geo = (37.386013, -122.082932)
    assert isinstance(loc.geo, vGeo)


def test_geo_setter_raises_on_bad_type():
    """geo setter raises TypeError on unsupported input."""
    loc = Location.new(name="Test")
    with pytest.raises(TypeError):
        loc.geo = "not a geo"


def test_structured_data_bytes_becomes_vbinary():
    """bytes passed to structured_data setter converts to vBinary per :rfc:`9073#section-6.6`."""
    event = Event.new(summary="Test")
    event.structured_data = b"\x89PNG\r\n"
    assert len(event.structured_data) == 1
    assert isinstance(event.structured_data[0], vBinary)
