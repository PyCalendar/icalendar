"""VTIMEZONE generation uses recurrence rules instead of ever growing RDATE lists.

See https://github.com/PyCalendar/icalendar/issues/2074
"""

import zoneinfo
from datetime import date, datetime, timedelta

import pytest

from icalendar import Timezone


def berlin(last_date: date, tzid: str = "Custom-Berlin") -> Timezone:
    return Timezone.from_tzinfo(
        zoneinfo.ZoneInfo("Europe/Berlin"), tzid=tzid, last_date=last_date
    )


@pytest.mark.parametrize("last_year", [2038, 2100, 2500, 9998])
def test_size_does_not_depend_on_last_date(last_year):
    """The size of the VTIMEZONE is constant."""
    assert len(berlin(date(last_year, 1, 1)).to_ical()) == len(
        berlin(date(2038, 1, 1)).to_ical()
    )
    assert len(berlin(date(9998, 1, 1)).to_ical()) < 2000


def test_open_ended_rules():
    ical = berlin(date(2100, 1, 1)).to_ical().decode()
    assert "RRULE:FREQ=YEARLY;BYDAY=-1SU;BYMONTH=3" in ical
    assert "RRULE:FREQ=YEARLY;BYDAY=-1SU;BYMONTH=10" in ical
    assert "UNTIL" not in ical


def test_summer_time_after_last_date():
    """The offsets after last_date are correct."""
    tz = berlin(date(2100, 1, 1)).to_tz()
    berlin_tz = zoneinfo.ZoneInfo("Europe/Berlin")
    d = datetime(2150, 7, 1, 12)
    assert d.replace(tzinfo=tz).utcoffset() == timedelta(hours=2)
    assert d.replace(tzinfo=tz).utcoffset() == d.replace(tzinfo=berlin_tz).utcoffset()
    d = datetime(2150, 1, 1, 12)
    assert d.replace(tzinfo=tz).utcoffset() == timedelta(hours=1)


@pytest.mark.parametrize(
    "tzid",
    [
        "Europe/Berlin",
        "America/New_York",
        "Australia/Sydney",  # southern hemisphere, first Sunday
        "Europe/London",
        "Asia/Singapore",  # no DST
        "Asia/Tehran",  # DST abolished in 2022
        "America/Sao_Paulo",  # DST abolished in 2019
    ],
)
def test_offsets_match_source_zone(tzid):
    """The generated VTIMEZONE has the same offsets as the zone it comes from."""
    source = zoneinfo.ZoneInfo(tzid)
    tz = Timezone.from_tzinfo(
        source, tzid="Custom-" + tzid.replace("/", "-"), last_date=date(2040, 1, 1)
    ).to_tz()
    d = datetime(1971, 1, 1, 12)
    while d.year < 2060:
        assert (
            d.replace(tzinfo=tz).utcoffset() == d.replace(tzinfo=source).utcoffset()
        ), d
        d += timedelta(days=1)


def test_zone_without_rule_has_no_rrule():
    """Only transitions that repeat are described as a rule."""
    ical = (
        Timezone.from_tzinfo(zoneinfo.ZoneInfo("Asia/Tehran"), tzid="Custom-Tehran")
        .to_ical()
        .decode()
    )
    assert "RRULE" not in ical
    assert "only works from" in ical


def test_rule_with_weekday_before_last_sunday():
    """Israel: the Friday before the last Sunday of March."""
    source = zoneinfo.ZoneInfo("Asia/Jerusalem")
    tz = Timezone.from_tzinfo(
        source, tzid="Custom-Jerusalem", last_date=date(2040, 1, 1)
    )
    ical = tz.to_ical().decode()
    assert (
        "RRULE:FREQ=YEARLY;BYDAY=FR;BYMONTHDAY=23,24,25,26,27,28,29;BYMONTH=3" in ical
    )
    custom = tz.to_tz()
    for year in (2024, 2025, 2026, 2033, 2050, 2051, 2052, 2100):
        for month in (3, 4, 10, 11):
            for day in range(1, 29):
                d = datetime(year, month, day, 12)
                assert (
                    d.replace(tzinfo=custom).utcoffset()
                    == d.replace(tzinfo=source).utcoffset()
                ), d


def test_short_runs_stay_rdates():
    """We need enough evidence to infer a rule."""
    ical = (
        Timezone.from_tzinfo(
            zoneinfo.ZoneInfo("Europe/Berlin"),
            tzid="Custom-Berlin",
            first_date=date(2020, 1, 1),
            last_date=date(2025, 1, 1),
        )
        .to_ical()
        .decode()
    )
    assert "RRULE" not in ical
    assert "RDATE" in ical
