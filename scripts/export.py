"""Forecast five years ahead from each series' latest year and write the page's data file."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from hasad import forecast
from hasad.data import GROUPS, fetch, read_single, read_yields
from hasad.gap import years_to_reach

ROOT = Path(__file__).resolve().parent.parent
STAPLES = ("wheat", "maize", "rice")


def main() -> None:
    paths = fetch(ROOT / "data")
    points = read_yields(paths["yields"])
    fertilizer = read_single(paths["fertilizer"])
    countries = [p for p in points if p.country not in GROUPS]
    width = json.loads((ROOT / "docs" / "results.json").read_text())["test"]["interval"][
        "log_half_width"
    ]
    # Refit on every origin whose five-year outcome is known.
    fitted = forecast.fit(forecast.build(countries, fertilizer, range(1970, 2014)))
    last = max(p.year for p in points)
    latest = forecast.build(points, fertilizer, range(last, last + 1))
    mid = forecast.predict(fitted, latest)
    ahead = {
        (c, crop): (float(m), float(m * np.exp(-width)), float(m * np.exp(width)))
        for (c, crop, _), m in zip(latest.keys, mid, strict=True)
    }
    trends = {
        (c, crop): float(s) for (c, crop, _), s in zip(latest.keys, latest.trend, strict=True)
    }
    data: dict = {"last_year": last, "horizon": forecast.HORIZON, "countries": {}}
    for (country, crop), years in sorted(forecast.series(points).items()):
        first = min(years)
        values = [years[y].tonnes if y in years else None for y in range(first, last + 1)]
        entry = {
            "first": first,
            "tonnes": values,
            "attainable": years[max(years)].attainable,
            "capped": [y - first for y in years if years[y].capped],
        }
        if (country, crop) in ahead:
            entry["forecast"] = [round(v, 3) for v in ahead[(country, crop)]]
            trend = trends[(country, crop)]
            entry["trend_pct"] = round(100 * (math.exp(trend) - 1), 2)
            entry["years_to_80"] = years_to_reach(values[-1], entry["attainable"], trend)
        fert = [fertilizer.get((country, y)) for y in range(2002, last + 1)]
        data["countries"].setdefault(country, {"crops": {}, "fertilizer": fert})["crops"][crop] = (
            entry
        )
    # Staples furthest from what their climate allows, today.
    rows = []
    for country, item in data["countries"].items():
        if country in GROUPS:
            continue
        for crop in STAPLES:
            entry = item["crops"].get(crop)
            if entry and entry["tonnes"][-1]:
                rows.append(
                    {
                        "country": country,
                        "crop": crop,
                        "reached": round(entry["tonnes"][-1] / entry["attainable"], 3),
                    }
                )
    data["furthest"] = sorted(rows, key=lambda r: r["reached"])[:12]
    # Staples still below 80% that grew fastest over the last ten years.
    rising = []
    for country, item in data["countries"].items():
        for crop in STAPLES:
            entry = item["crops"].get(crop, {})
            if "trend_pct" in entry and (entry["years_to_80"] or 0) > 0:
                rising.append(
                    {
                        "country": country,
                        "crop": crop,
                        "pace": entry["trend_pct"],
                        "years_to_80": entry["years_to_80"],
                    }
                )
    data["fastest"] = sorted(rising, key=lambda r: -r["pace"])[:7]
    (ROOT / "docs" / "data.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(len(data["countries"]), "countries,", len(ahead), "forecasts,", data["furthest"][:3])


if __name__ == "__main__":
    main()
