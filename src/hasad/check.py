"""Check the rebuilt yields against wheat yields that FAO published directly."""

from __future__ import annotations

import numpy as np

from .data import Point


def against_wheat(points: list[Point], measured: dict[tuple[str, int], float]) -> dict:
    pairs = [
        (p.tonnes, measured[(p.country, p.year)])
        for p in points
        if p.crop == "wheat" and not p.capped and (p.country, p.year) in measured
    ]
    rebuilt, published = np.array(pairs).T
    error = np.abs(rebuilt - published)
    return {
        "pairs": len(pairs),
        "correlation": round(float(np.corrcoef(rebuilt, published)[0, 1]), 4),
        "mean_absolute_error_t_per_ha": round(float(error.mean()), 4),
        "within_0.05_t": round(float((error <= 0.05).mean()), 4),
    }
