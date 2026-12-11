import datetime

import pytest

from icalendar.prop import (
    vBoolean,
    vCalAddress,
    vCategory,
    vDatetime,
    vDuration,
    vFloat,
    vFrequency,
    vGeo,
    vInline,
    vInt,
    vMonth,
    vRecur,
    vText,
    vUri,
    vUTCOffset,
    vWeekday,
)


def test_param_vCategory():
    obj = vCategory(["Work", "Personal"], params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vCategory)
    assert obj.params["SOME_PARAM"] == "VALUE"


def test_param_vCalAddress():
    obj = vCalAddress("mailto:jane_doe@example.com", params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vCalAddress)
    assert obj.params["SOME_PARAM"] == "VALUE"


def test_param_vWeekday():
    obj = vWeekday("2FR", params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vWeekday)
    assert obj.params["SOME_PARAM"] == "VALUE"


def test_param_vBoolean():
    obj = vBoolean(True, params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vBoolean)
    assert obj.params["SOME_PARAM"] == "VALUE"


def test_param_vDuration():
    td = datetime.timedelta(days=15, seconds=18020)
    obj = vDuration(td, params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vDuration)
    assert obj.params["SOME_PARAM"] == "VALUE"


def test_param_vFloat():
    obj = vFloat("1.333", params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vFloat)
    assert obj.params["SOME_PARAM"] == "VALUE"


def test_param_vGeo():
    obj = vGeo((37.386013, -122.082932), params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vGeo)
    assert obj.params["SOME_PARAM"] == "VALUE"


@pytest.mark.parametrize(
    "geo",
    [
        "37.386013;-122.082932",
        "37",
        "nonsense",
    ],
)
def test_vGeo_rejects_string(geo):
    """The constructor must reject strings instead of silently misparsing them."""
    with pytest.raises(ValueError):
        vGeo(geo)


@pytest.mark.parametrize(
    "rule",
    [
        "DAILY",
        "nonsense",
        "FREQ=DAILY;INVALID",
        "FREQ=DAILY;;COUNT=5",
    ],
)
def test_vRecur_rejects_invalid_string(rule):
    """Invalid recurrence rules must not be silently ignored."""
    with pytest.raises(ValueError):
        vRecur(rule)


def test_vRecur_accepts_trailing_semicolon():
    """A trailing semicolon must remain supported (issue #157)."""
    recur = vRecur("FREQ=DAILY;")
    assert recur.to_ical() == b"FREQ=DAILY"


def test_vRecur_string_requires_freq():
    """A recurrence rule string passed to the constructor must contain FREQ."""
    with pytest.raises(ValueError, match="FREQ"):
        vRecur("COUNT=10")


@pytest.mark.parametrize("rule", ["FREQ=DAILY", "FREQ=DAILY;"])
def test_vRecur_string_with_freq(rule):
    """A recurrence rule string with FREQ is accepted by the constructor."""
    assert vRecur(rule) == {"FREQ": ["DAILY"]}


def test_vRecur_from_ical_accepts_partial_rule():
    """from_ical() still parses partial rules without FREQ, as RFC 7529 tests use."""
    assert vRecur.from_ical("BYMONTH=10") == {"BYMONTH": [10]}


def test_vRecur_keywords_accept_partial_rule():
    """Keyword arguments do not require FREQ."""
    assert vRecur(BYMONTH=10).to_ical() == b"BYMONTH=10"


def test_param_vInt():
    obj = vInt("87", params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vInt)
    assert obj.params["SOME_PARAM"] == "VALUE"


def test_param_vInline():
    obj = vInline("sometxt", params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vInline)
    assert obj.params["SOME_PARAM"] == "VALUE"


def test_param_vText():
    obj = vText("sometxt", params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vText)
    assert obj.params["SOME_PARAM"] == "VALUE"


def test_param_vMonth():
    obj = vMonth(1, params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vMonth)
    assert obj.params["SOME_PARAM"] == "VALUE"


def test_vMonth_validation():
    """Test validation of vMonth with leap month format."""
    # Valid cases
    assert vMonth(1) == 1
    assert vMonth("1") == 1
    assert vMonth("5L") == 5
    assert vMonth("5L").leap

    # Invalid cases
    with pytest.raises(ValueError, match="Invalid month"):
        vMonth("L")  # Just L without digits

    with pytest.raises(ValueError, match="Invalid month"):
        vMonth("1LL")  # Double L

    with pytest.raises(ValueError, match="Invalid month"):
        vMonth("abc")  # Letters not in valid format

    with pytest.raises(ValueError, match="Invalid month"):
        vMonth("")  # Empty string

    # Non-ASCII digits pass ``str.isdigit`` but are not RFC month values.
    with pytest.raises(ValueError, match="Invalid month"):
        vMonth("١٢")  # Arabic-Indic "12", silently accepted before

    with pytest.raises(ValueError, match="Invalid month"):
        vMonth("²")  # superscript two, leaked a raw int() error before

    with pytest.raises(ValueError, match="Invalid month"):
        vMonth("٥L")  # Arabic-Indic "5" with leap suffix


def test_param_vUTCOffset():
    obj = vUTCOffset(
        datetime.timedelta(days=-1, seconds=68400), params={"SOME_PARAM": "VALUE"}
    )
    assert isinstance(obj, vUTCOffset)
    assert obj.params["SOME_PARAM"] == "VALUE"


def test_param_vFrequency():
    obj = vFrequency("DAILY", params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vFrequency)
    assert obj.params["SOME_PARAM"] == "VALUE"


def test_param_vRecur():
    obj = vRecur({"FREQ": ["DAILY"], "COUNT": [10]}, params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vRecur)
    assert obj.params["SOME_PARAM"] == "VALUE"


def test_param_vDatetime():
    dt = datetime.datetime(2025, 3, 16, 14, 30, 0, tzinfo=datetime.timezone.utc)
    obj = vDatetime(dt, params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vDatetime)
    assert obj.params["SOME_PARAM"] == "VALUE"


def test_param_vUri():
    obj = vUri("WWW.WESBITE.COM", params={"SOME_PARAM": "VALUE"})
    assert isinstance(obj, vUri)
    assert obj.params["SOME_PARAM"] == "VALUE"


@pytest.mark.parametrize(
    ("property_name", "value"),
    [
        ("GEO", "37.386013;-122.082932"),
        ("RRULE", "DAILY"),
        ("RRULE", "COUNT=10"),
    ],
)
def test_event_rejects_invalid_property_strings(property_name, value):
    """Invalid property strings must not be silently accepted by Event.add."""
    from icalendar import Event

    event = Event()

    with pytest.raises(ValueError):
        event.add(property_name, value)
