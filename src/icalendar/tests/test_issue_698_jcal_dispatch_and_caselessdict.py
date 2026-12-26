"""Tests for previously uncovered lines (see issue #698)."""

from icalendar.caselessdict import CaselessDict
from icalendar.prop import vCalAddress, vCategory, vFloat, vGeo, vText
from icalendar.prop.request_status import vRequestStatus


def test_vfloat_from_jcal_geo_returns_vgeo():
    """A GEO property parsed through vFloat is delegated to vGeo."""
    prop = vFloat.from_jcal(["geo", {}, "float", [37.386013, -122.082932]])
    assert isinstance(prop, vGeo)
    assert prop.latitude == 37.386013
    assert prop.longitude == -122.082932


def test_vtext_from_jcal_request_status_returns_vrequeststatus():
    """A REQUEST-STATUS property parsed through vText is delegated."""
    prop = vText.from_jcal(["request-status", {}, "text", ["2.0", "Success"]])
    assert isinstance(prop, vRequestStatus)
    assert prop.code == (2, 0)
    assert prop.description == "Success"


def test_vcategory_eq_unrelated_type_is_not_implemented():
    """Comparing vCategory to an unrelated type defers to Python."""
    cats = vCategory(["HOME", "WORK"])
    assert cats.__eq__(42) is NotImplemented
    assert cats != 42


def test_unknown_cutype_value_is_kept_as_string():
    """An x-name CUTYPE not in the enum is returned unchanged.

    RFC 5545 allows x-name values for CUTYPE, so unknown values must
    not raise and should be passed through as-is.
    """
    addr = vCalAddress("mailto:bot@example.com", params={"CUTYPE": "X-ROBOT"})
    assert addr.CUTYPE == "X-ROBOT"


def test_caselessdict_update_with_iterable_of_pairs():
    """update() accepts an iterable of (key, value) pairs, not only mappings."""
    d = CaselessDict()
    d.update([("location", "Room 1"), ("Summary", "Standup")])
    assert d["LOCATION"] == "Room 1"
    assert d["summary"] == "Standup"
