"""Broad mode vs. specific submode for basic and extended route types (v0.5.1)."""
from __future__ import annotations

import pytest

from gtfs2geojson import convert, list_modes
from gtfs2geojson.converter import _classify


@pytest.mark.parametrize("route_type, mode, submode", [
    (3, "Bus", "Bus"),
    (700, "Bus", "Bus"),
    (701, "Bus", "RegionalBus"),
    (714, "Bus", "Bus"),            # unlisted code → block fallback
    (1, "Metro", "Metro"),
    (400, "Metro", "UrbanRail"),
    (403, "Metro", "Metro"),
    (405, "Monorail", "Metro"),     # override on mode, block label for submode
    (109, "Rail", "SuburbanRail"),
    (117, "Rail", "Rail"),
    (1100, "Air", "Air"),
    (1501, "Taxi", "Taxi"),
    (99, "Other", "Other"),         # unknown basic code
    (5000, "Other", "Other"),       # out of range
])
def test_classify(route_type, mode, submode):
    got_mode, got_submode, colour = _classify(route_type)
    assert (got_mode, got_submode) == (mode, submode)
    assert colour.startswith("#") and len(colour) == 7


def _mixed_bus_feed(demo_files):
    files = dict(demo_files)
    files["routes.txt"] = (
        "route_id,agency_id,route_short_name,route_long_name,route_type\n"
        "B1,DEMO,1,Basic,3\n"
        "M1,DEMO,2,Regional,701\n"
        "T1,DEMO,3,Replacement,714\n"
    )
    return files


def _route_ids(geo):
    return {f["properties"]["route_id"]
            for f in geo["features"] if f["properties"]["feature_type"] == "route"}


def test_mode_filter_includes_extended_bus_codes(demo_files, feed_factory):
    feed = feed_factory(_mixed_bus_feed(demo_files))
    assert _route_ids(convert(feed, modes=["Bus"])) == {"B1", "M1", "T1"}


def test_mode_filter_accepts_submode(demo_files, feed_factory):
    feed = feed_factory(_mixed_bus_feed(demo_files))
    assert _route_ids(convert(feed, modes=["regionalbus"])) == {"M1"}


def test_route_features_carry_submode(demo_files, feed_factory):
    geo = convert(feed_factory(_mixed_bus_feed(demo_files)))
    by_id = {f["properties"]["route_id"]: f["properties"]
             for f in geo["features"] if f["properties"]["feature_type"] == "route"}
    assert by_id["M1"]["mode"] == "Bus"
    assert by_id["M1"]["submode"] == "RegionalBus"
    assert by_id["B1"]["submode"] == "Bus"


def test_list_modes_groups_extended_codes(demo_files, feed_factory):
    assert list_modes(feed_factory(_mixed_bus_feed(demo_files))) == {"Bus": 3}
