"""vRecur is typed over the values it stores (Issue #1930).

The values of a :class:`~icalendar.prop.vRecur` are parsed Python values:
``int`` for the numeric rule parts, ``str`` for the text rule parts and
``date``/``datetime`` for ``UNTIL``. These tests pin the value types that
:class:`~icalendar.prop.recur.recur.RecurValue` documents for type
checkers.
"""

from datetime import date, datetime

from icalendar.prop import vRecur
from icalendar.prop.recur import RecurValue


def test_recur_value_is_the_union_of_parsed_value_types():
    """RecurValue covers every parsed rule-part value type."""
    assert RecurValue == int | str | date | datetime


def test_numeric_rule_parts_are_stored_as_ints():
    """COUNT, INTERVAL, BYMONTHDAY and BYSETPOS parse to int subclasses."""
    recur = vRecur.from_ical(
        "FREQ=DAILY;COUNT=10;INTERVAL=2;BYMONTHDAY=1,15;BYSETPOS=-1"
    )
    for key in ("COUNT", "INTERVAL", "BYMONTHDAY", "BYSETPOS"):
        assert all(isinstance(value, int) for value in recur[key]), key


def test_bymonth_is_stored_as_ints():
    """BYMONTH parses to vMonth, which is an int subclass."""
    recur = vRecur.from_ical("FREQ=YEARLY;BYMONTH=1,10")
    assert all(isinstance(value, int) for value in recur["BYMONTH"])


def test_text_rule_parts_are_stored_as_strs():
    """FREQ, BYDAY, WKST, SKIP and RSCALE parse to str subclasses."""
    recur = vRecur.from_ical("FREQ=WEEKLY;BYDAY=TU,TH;WKST=MO;RSCALE=islamic;SKIP=OMIT")
    for key in ("FREQ", "BYDAY", "WKST", "RSCALE", "SKIP"):
        assert all(isinstance(value, str) for value in recur[key]), key


def test_until_is_stored_as_a_date_or_datetime():
    """UNTIL is kept as a raw date or datetime, not wrapped in a property."""
    recur = vRecur.from_ical("FREQ=DAILY;UNTIL=19971007T000000Z")
    (until,) = recur["UNTIL"]
    assert isinstance(until, (date, datetime))


def test_parsed_values_are_usually_stored_as_lists():
    """Each rule part maps to a list so it can repeat."""
    recur = vRecur.from_ical("FREQ=DAILY;COUNT=10")
    assert isinstance(recur["FREQ"], list)
    assert isinstance(recur["COUNT"], list)


def test_a_single_value_is_also_accepted():
    """A value assigned directly does not have to be a list."""
    recur = vRecur(FREQ=["DAILY"])
    recur["COUNT"] = 10
    assert recur["COUNT"] == 10
    assert recur.to_ical() == b"FREQ=DAILY;COUNT=10"
