"""Do countries that raised fertilizer use also raise yields? An association, not a cause."""

from __future__ import annotations

import math

import numpy as np

from .data import Point


def growth_pairs(
    points: list[Point], fertilizer: dict[tuple[str, int], float], crop: str, start: int, end: int
) -> list[tuple[str, float, float]]:
    """Per country: yearly growth of fertilizer use and of the crop's yield between two years."""
    yields = {(p.country, p.year): p.tonnes for p in points if p.crop == crop and not p.capped}
    span = end - start
    pairs = []
    for country in sorted({c for c, _ in yields}):
        ends = [(country, start), (country, end)]
        if all(k in yields for k in ends) and all(fertilizer.get(k, 0) > 0 for k in ends):
            f = math.log(fertilizer[ends[1]] / fertilizer[ends[0]]) / span
            y = math.log(yields[ends[1]] / yields[ends[0]]) / span
            pairs.append((country, f, y))
    return pairs


def rank_correlation(a: np.ndarray, b: np.ndarray) -> float:
    """Spearman's rho, which a few extreme countries cannot dominate."""
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


def summary(pairs: list[tuple[str, float, float]], rounds: int = 2000, seed: int = 7) -> dict:
    f = np.array([p[1] for p in pairs])
    y = np.array([p[2] for p in pairs])
    rng = np.random.default_rng(seed)
    draws = [
        rank_correlation(f[i], y[i])
        for i in (rng.integers(0, len(f), len(f)) for _ in range(rounds))
    ]
    low, high = np.percentile(draws, [2.5, 97.5])
    return {
        "countries": len(pairs),
        "spearman": round(rank_correlation(f, y), 3),
        "ci95": [round(float(low), 3), round(float(high), 3)],
    }
