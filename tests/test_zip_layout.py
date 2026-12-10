"""Zips that wrap the feed in a folder (v0.5.1)."""
from __future__ import annotations

import zipfile

from gtfs2geojson import convert, list_modes
from gtfs2geojson.converter import _zip_entry_index


def _zip(path, entries):
    with zipfile.ZipFile(path, "w") as zf:
        for name, body in entries.items():
            zf.writestr(name, body)
    return path


def test_feed_in_subfolder_converts(tmp_path, demo_files):
    p = _zip(tmp_path / "nested.zip", {f"gtfs/{k}": v for k, v in demo_files.items()})
    geo = convert(p)
    assert len([f for f in geo["features"] if f["properties"]["feature_type"] == "route"]) == 3
    assert list_modes(p) == {"Bus": 1, "Metro": 1, "Tram": 1}


def test_macosx_entries_are_ignored(tmp_path, demo_files):
    entries = {f"feed/{k}": v for k, v in demo_files.items()}
    entries["__MACOSX/feed/._routes.txt"] = "\x00\x05garbage"
    geo = convert(_zip(tmp_path / "mac.zip", entries))
    assert len(geo["features"]) > 0


def test_root_files_win_over_nested_copies():
    idx = _zip_entry_index(["routes.txt", "stops.txt", "old/routes.txt"])
    assert idx["routes.txt"] == "routes.txt"


def test_lookup_is_case_insensitive():
    idx = _zip_entry_index(["GTFS/Routes.TXT", "GTFS/stops.txt"])
    assert idx["routes.txt"] == "GTFS/Routes.TXT"
