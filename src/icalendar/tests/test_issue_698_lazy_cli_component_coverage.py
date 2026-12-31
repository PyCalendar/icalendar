"""Tests covering uncovered branches in lazy parsing, Component, vBroken, and CLI.

Contributes to #698.
"""

from __future__ import annotations

import runpy
import sys
import tempfile
from datetime import time
from pathlib import Path
from unittest import mock

import pytest

from icalendar import Event, LazyCalendar, cli, vBroken
from icalendar.cal.lazy import InitialSubcomponentsStrategy
from icalendar.parser.ical.component import ComponentIcalParser
from icalendar.parser.ical.lazy import LazySubcomponent


def test_lazy_calendar_add_component_after_parse():
    """Adding a component after subcomponents are parsed updates it cleanly."""
    cal = LazyCalendar.from_ical(
        b"BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Test//Test//EN\r\nEND:VCALENDAR\r\n"
    )
    assert cal.subcomponents == []
    assert not cal.is_lazy()

    event = Event()
    event.add("SUMMARY", "Added after parse")
    cal.add_component(event)

    assert len(cal.subcomponents) == 1
    assert str(cal.events[0]["SUMMARY"]) == "Added after parse"


def test_initial_subcomponents_strategy_rejects_nonempty():
    """Assigning non-empty subcomponents to InitialSubcomponentsStrategy fails."""
    strategy = InitialSubcomponentsStrategy()

    with pytest.raises(ValueError, match="Cannot set subcomponents"):
        strategy.set_components([Event()])


def test_lazy_subcomponent_helpers_and_walk_type_error():
    """Cover LazySubcomponent helpers and invalid non-string walk input."""
    sub = LazySubcomponent("VEVENT", mock.Mock(spec=ComponentIcalParser))
    assert sub.is_lazy()
    assert repr(sub) == "LazySubcomponent(name=VEVENT, parsed=False)"

    with pytest.raises(TypeError, match="name must be a string"):
        sub.walk(123)  # type: ignore[arg-type]


def test_component_decoded_list_missing_key_and_infer_value():
    """Cover Component.decoded list/missing-key branches and VALUE inference."""
    event = Event()
    event.add("ATTACH", "https://example.com/a")
    event.add("ATTACH", "https://example.com/b")
    assert event.decoded("ATTACH") == [
        "https://example.com/a",
        "https://example.com/b",
    ]

    with pytest.raises(KeyError, match="X-MISSING"):
        event.decoded("X-MISSING")

    event.add("EXDATE", [])
    event.add("RDATE", [time(9, 0), time(10, 0)])
    assert event["RDATE"].dts[0].params.get("VALUE") == "TIME"


def test_vbroken_examples():
    """Cover vBroken.examples classmethod."""
    examples = vBroken.examples()
    assert len(examples) == 1
    assert isinstance(examples[0], vBroken)
    assert examples[0].property_name == "DTSTART"


def test_cli_main_writes_to_output_file():
    """CLI writes formatted event summaries when --output targets a file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        ics_file = tmp / "sample.ics"
        out_file = tmp / "summary.txt"
        ics_file.write_text(
            "BEGIN:VCALENDAR\n"
            "VERSION:2.0\n"
            "BEGIN:VEVENT\n"
            "SUMMARY:CLI File Output\n"
            "DTSTART:20260101T100000Z\n"
            "DTEND:20260101T110000Z\n"
            "END:VEVENT\n"
            "END:VCALENDAR\n",
            encoding="utf-8",
        )

        with mock.patch.object(
            sys, "argv", ["icalendar", "--output", str(out_file), str(ics_file)]
        ):
            cli.main()

        content = out_file.read_text(encoding="utf-8")
        assert "Summary    : CLI File Output" in content


def test_cli_module_main_entrypoint(capsys):
    """Running icalendar.cli as __main__ invokes main()."""
    with tempfile.TemporaryDirectory() as tmpdir:
        ics_file = Path(tmpdir) / "sample.ics"
        ics_file.write_text(
            "BEGIN:VCALENDAR\n"
            "VERSION:2.0\n"
            "BEGIN:VEVENT\n"
            "SUMMARY:Module Entry\n"
            "DTSTART:20260101T100000Z\n"
            "DTEND:20260101T110000Z\n"
            "END:VEVENT\n"
            "END:VCALENDAR\n",
            encoding="utf-8",
        )

        with (
            mock.patch.dict(sys.modules),
            mock.patch.object(sys, "argv", ["icalendar", str(ics_file)]),
        ):
            sys.modules.pop("icalendar.cli", None)
            runpy.run_module("icalendar.cli", run_name="__main__")

    captured = capsys.readouterr()
    assert "Summary    : Module Entry" in captured.out
