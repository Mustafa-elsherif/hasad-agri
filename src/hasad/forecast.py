"""Five-year yield forecasts from each series' own history, plus inputs that drive yields."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor

from .data import CROPS, Point

HORIZON = 5
WINDOW = 10
FEATURES = (
    "crop",
    "log_yield",
    "recent_mean_ratio",
    "trend_per_year",
    "volatility",
    "gap_share",
    "capped_share",
    "log_fertilizer",
    "years_of_history",
)


@dataclass(frozen=True)
class Examples:
    keys: list[tuple[str, str, int]]  # country, crop, origin year
    x: np.ndarray
    start: np.ndarray  # yield at the origin
    target: np.ndarray  # yield HORIZON years later, NaN when unknown
    trend: np.ndarray  # log-trend per year over the window


def series(points: list[Point]) -> dict[tuple[str, str], dict[int, Point]]:
    out: dict[tuple[str, str], dict[int, Point]] = defaultdict(dict)
    for p in points:
        out[(p.country, p.crop)][p.year] = p
    return out


def _fertilizer(table: dict[tuple[str, int], float], country: str, year: int) -> float:
    """Most recent use at or before ``year``, within five years; NaN if none."""
    for back in range(6):
        if (country, year - back) in table:
            return float(np.log1p(table[(country, year - back)]))
    return float("nan")


def build(
    points: list[Point], fertilizer: dict[tuple[str, int], float], origins: range
) -> Examples:
    keys, rows, start, target, trend = [], [], [], [], []
    for (country, crop), years in series(points).items():
        first = min(years)
        for t in origins:
            window = [years.get(y) for y in range(t - WINDOW + 1, t + 1)]
            if any(w is None for w in window) or window[-1].capped:
                continue
            values = np.log([w.tonnes for w in window])
            slope = float(np.polyfit(np.arange(WINDOW), values, 1)[0])
            later = years.get(t + HORIZON)
            keys.append((country, crop, t))
            rows.append(
                [
                    CROPS.index(crop),
                    values[-1],
                    float(np.mean(values[-3:]) - values[-1]),
                    slope,
                    float(np.std(np.diff(values))),
                    1 - window[-1].tonnes / window[-1].attainable,
                    float(np.mean([w.capped for w in window])),
                    _fertilizer(fertilizer, country, t),
                    t - first,
                ]
            )
            start.append(window[-1].tonnes)
            target.append(later.tonnes if later and not later.capped else np.nan)
            trend.append(slope)
    return Examples(keys, np.array(rows, float), np.array(start), np.array(target), np.array(trend))


def baselines(examples: Examples) -> dict[str, np.ndarray]:
    """Forecasts that need no learning."""
    s, t = examples.start, examples.trend
    return {
        "No change": s,
        "Ten-year trend": s * np.exp(t * HORIZON),
        "Half the trend": s * np.exp(0.5 * t * HORIZON),
    }


def model(seed: int = 7) -> HistGradientBoostingRegressor:
    """Predicts the log ratio of the future yield to today's."""
    return HistGradientBoostingRegressor(
        loss="absolute_error",
        max_iter=400,
        learning_rate=0.04,
        max_leaf_nodes=20,
        min_samples_leaf=30,
        l2_regularization=1.0,
        categorical_features=[0],
        random_state=seed,
    )


def fit(examples: Examples, seed: int = 7) -> HistGradientBoostingRegressor:
    known = ~np.isnan(examples.target)
    goal = np.log(examples.target[known] / examples.start[known])
    return model(seed).fit(examples.x[known], goal)


def predict(fitted: HistGradientBoostingRegressor, examples: Examples) -> np.ndarray:
    return examples.start * np.exp(fitted.predict(examples.x))


def interval_width(predicted: np.ndarray, actual: np.ndarray, coverage: float = 0.8) -> float:
    """Log-scale half width that covered ``coverage`` of held-out errors (split conformal)."""
    errors = np.abs(np.log(actual / predicted))
    n = len(errors)
    rank = min(int(np.ceil((n + 1) * coverage)), n) - 1
    return float(np.sort(errors)[rank])
