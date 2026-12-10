"""Coordinate rounding via precision= / --precision (v0.5.1)."""
from __future__ import annotations

import json

import pytest

from gtfs2geojson import convert
from gtfs2geojson.__main__ import main
from gtfs2geojson.converter import _round_line


def _all_coords(geo):
    for f in geo["features"]:
        g = f["geometry"]
        if g["type"] == "Point":
            yield g["coordinates"]
        elif g["type"] == "LineString":
            yield from g["coordinates"]
        else:
            for line in g["coordinates"]:
                yield from line


def test_precision_rounds_all_coordinates(demo_zip):
    geo = convert(demo_zip, precision=2)
    for x, y in _all_coords(geo):
        assert round(x, 2) == x and round(y, 2) == y


def test_precision_none_leaves_coordinates_untouched(demo_zip):
    assert convert(demo_zip) == convert(demo_zip, precision=None)


def test_length_is_computed_before_rounding(demo_zip):
    full = {f["properties"]["route_id"]: f["properties"]["length_km"]
            for f in convert(demo_zip)["features"] if "route_id" in f["properties"]}
    rounded = {f["properties"]["route_id"]: f["properties"]["length_km"]
               for f in convert(demo_zip, precision=1)["features"] if "route_id" in f["properties"]}
    assert full == rounded


def test_round_line_drops_consecutive_duplicates():
    line = [[1.0001, 2.0001], [1.0002, 2.0002], [1.5, 2.5]]
    assert _round_line(line, 2) == [[1.0, 2.0], [1.5, 2.5]]


def test_round_line_never_collapses_below_two_points():
    assert _round_line([[1.0001, 2.0], [1.0002, 2.0]], 2) == [[1.0, 2.0], [1.0, 2.0]]


def test_negative_precision_rejected(demo_zip):
    with pytest.raises(ValueError):
        convert(demo_zip, precision=-1)


def test_cli_precision(demo_zip, capsys):
    assert main([str(demo_zip), "--precision", "3"]) == 0
    geo = json.loads(capsys.readouterr().out)
    for x, y in _all_coords(geo):
        assert round(x, 3) == x and round(y, 3) == y
