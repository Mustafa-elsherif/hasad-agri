"""The shipped page data must be internally consistent."""

import json
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parent.parent / "docs" / "data.json").read_text())


def test_every_series_has_one_value_per_year():
    for item in DATA["countries"].values():
        for entry in item["crops"].values():
            assert len(entry["tonnes"]) == DATA["last_year"] - entry["first"] + 1
            assert all(v is None or v > 0 for v in entry["tonnes"])
            assert all(0 <= i < len(entry["tonnes"]) for i in entry["capped"])


def test_forecast_ranges_hold_their_middle():
    for item in DATA["countries"].values():
        for entry in item["crops"].values():
            if "forecast" in entry:
                mid, low, high = entry["forecast"]
                assert 0 < low < mid < high


def test_ranking_is_sorted_and_names_only_countries():
    reached = [r["reached"] for r in DATA["furthest"]]
    assert reached == sorted(reached)
    assert "World" not in {r["country"] for r in DATA["furthest"]}
