"""Backtest the forecasts on years the model never saw, then forecast from the latest year."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from hasad import forecast
from hasad.check import against_wheat
from hasad.data import GROUPS, fetch, read_single, read_yields
from hasad.inputs import growth_pairs, summary

ROOT = Path(__file__).resolve().parent.parent
TRAIN, VALID, TEST = range(1970, 2004), range(2004, 2009), range(2009, 2014)


def scores(predicted: np.ndarray, actual: np.ndarray, groups: list[str]) -> dict:
    error = np.abs(predicted - actual)
    pct = error / actual
    # Interval over series: resample countries, since a country's crops move together.
    _, index = np.unique(groups, return_inverse=True)
    rng = np.random.default_rng(7)
    sums, counts = np.bincount(index, pct), np.bincount(index)
    picks = rng.integers(0, len(sums), (2000, len(sums)))
    low, high = np.percentile(sums[picks].sum(1) / counts[picks].sum(1), [2.5, 97.5])
    return {
        "mean_abs_error_t_per_ha": round(float(error.mean()), 3),
        "median_pct_error": round(float(np.median(pct)), 4),
        "mean_pct_error": round(float(pct.mean()), 4),
        "mean_pct_error_ci95": [round(float(low), 4), round(float(high), 4)],
    }


def main() -> None:
    paths = fetch(ROOT / "data")
    points = read_yields(paths["yields"])
    fertilizer = read_single(paths["fertilizer"])
    report: dict = {
        "points": len(points),
        "capped_points": sum(p.capped for p in points),
        "wheat_check": against_wheat(points, read_single(paths["wheat"])),
    }
    countries = [p for p in points if p.country not in GROUPS]
    train, valid, test = (forecast.build(countries, fertilizer, r) for r in (TRAIN, VALID, TEST))
    fitted = forecast.fit(train)
    known_v, known_t = ~np.isnan(valid.target), ~np.isnan(test.target)
    width = forecast.interval_width(forecast.predict(fitted, valid)[known_v], valid.target[known_v])
    groups = [k[0] for k, ok in zip(test.keys, known_t, strict=True) if ok]
    actual = test.target[known_t]
    candidates = {**forecast.baselines(test), "Boosted trees": forecast.predict(fitted, test)}
    report["test"] = {
        "origins": f"{TEST.start} to {TEST.stop - 1}",
        "forecasts": int(known_t.sum()),
        "countries": len(set(groups)),
        "models": {n: scores(p[known_t], actual, groups) for n, p in candidates.items()},
    }
    best = candidates["Boosted trees"][known_t]
    inside = np.abs(np.log(actual / best)) <= width
    report["test"]["interval"] = {
        "target": 0.8,
        "log_half_width": round(width, 4),
        "covered": round(float(inside.mean()), 4),
    }
    by_crop = {}
    crops = np.array([k[1] for k, ok in zip(test.keys, known_t, strict=True) if ok])
    for crop in sorted(set(crops)):
        mask = crops == crop
        base = np.abs(test.start[known_t][mask] - actual[mask]) / actual[mask]
        mine = np.abs(best[mask] - actual[mask]) / actual[mask]
        by_crop[crop] = {
            "forecasts": int(mask.sum()),
            "model_pct_error": round(float(mine.mean()), 4),
            "no_change_pct_error": round(float(base.mean()), 4),
        }
    report["test"]["by_crop"] = by_crop
    # Coverage of the range, crop by crop: a range that holds overall can fail for one crop.
    for crop, item in by_crop.items():
        mask = crops == crop
        item["inside_range"] = round(float(inside[mask].mean()), 3)
    report["fertilizer_and_yield_2002_2014"] = {
        crop: summary(growth_pairs(countries, fertilizer, crop, 2002, 2014))
        for crop in ("wheat", "maize", "rice")
    }
    (ROOT / "docs" / "results.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
