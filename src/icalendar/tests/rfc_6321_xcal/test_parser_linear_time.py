"""Regression test for the quadratic run time of the xCal parser.

:meth:`XCalParser.done` copied the remaining child elements into a new list for
every element it parsed, and ``_parse_tag()`` deleted from the front of that
list, so consuming ``n`` sibling elements cost ``O(n**2)`` instead of ``O(n)``:
an xCal document with many properties, parameters, values or components took
seconds to minutes to parse. The children are kept in a deque now, where both
operations are ``O(1)``.
"""

import time
from xml.etree.ElementTree import fromstring

import pytest

from icalendar import Calendar
from icalendar.parser.xcal.base import XCalParser

#: The number of sibling elements to parse.
N = 50_000

#: Consuming N children takes under a second with the fix and 9 s to 15 s
#: without it, both measured under coverage, so this bound is far from either:
#: it does not flake on a slow CI runner and still catches a return of the
#: quadratic behaviour.
SECONDS = 3


@pytest.fixture
def many_children():
    """An element with N children, all of which can be consumed."""
    children = "<x-c/>" * N
    return fromstring(
        '<components xmlns="urn:ietf:params:xml:ns:icalendar-2.0">'
        f"{children}</components>"
    )


def test_done_consumes_the_children_in_linear_time(many_children):
    """done() drops one child without copying the ones that are left."""
    parser = XCalParser(many_children)
    start = time.perf_counter()
    while not parser.is_finished():
        parser.done()
    assert time.perf_counter() - start < SECONDS


def test_parse_tags_finds_the_children_in_linear_time(many_children):
    """parse_tags() drops each match without copying the ones that are left."""
    parser = XCalParser(many_children)
    start = time.perf_counter()
    children = parser.parse_tags("x-c")
    assert time.perf_counter() - start < SECONDS
    assert len(children) == N


def test_a_document_with_many_parameter_values_parses_quickly():
    """Component.from_xcal is linear in the number of sibling elements.

    The unpatched parser needs 14 s for this document under coverage.
    """
    values = "<text>a</text>" * N
    xcal = (
        '<icalendar xmlns="urn:ietf:params:xml:ns:icalendar-2.0"><vcalendar>'
        f"<properties><summary><parameters><x-p>{values}</x-p></parameters>"
        "<text>s</text></summary></properties>"
        "</vcalendar></icalendar>"
    ).encode()
    start = time.perf_counter()
    calendar = Calendar.from_xcal(xcal)[0]
    assert time.perf_counter() - start < 5
    assert len(calendar["SUMMARY"].params["X-P"]) == N
