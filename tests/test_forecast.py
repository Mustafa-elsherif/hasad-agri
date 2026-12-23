import math

import numpy as np

from hasad.data import Point
from hasad.forecast import FEATURES, HORIZON, WINDOW, baselines, build, interval_width


def grow(country, crop, rate, years, attainable=50.0):
    return [Point(country, crop, y, round(2 * math.exp(rate * (y - 1990)), 6), attainable, False)
            for y in years]  # fmt: skip


def test_examples_need_a_full_window_and_mark_unknown_targets():
    points = grow("A", "wheat", 0.02, range(1990, 2010))
    ex = build(points, {}, range(1990, 2010))
    assert [k[2] for k in ex.keys] == list(range(1990 + WINDOW - 1, 2010))
    known = ~np.isnan(ex.target)
    assert [k[2] for k, ok in zip(ex.keys, known, strict=True) if ok] == list(
        range(1999, 2010 - HORIZON)
    )
    assert ex.x.shape[1] == len(FEATURES)


def test_trend_baseline_is_exact_on_steady_growth():
    ex = build(grow("A", "maize", 0.03, range(1990, 2010)), {}, range(1999, 2004))
    known = ~np.isnan(ex.target)
    trend = baselines(ex)["Ten-year trend"]
    assert np.allclose(trend[known], ex.target[known], rtol=1e-6)


def test_gaps_and_capped_origins_are_skipped():
    points = grow("A", "rice", 0.01, [*range(1990, 1995), *range(1996, 2010)])
    assert all(k[2] >= 2005 for k in build(points, {}, range(1990, 2010)).keys)
    capped = [Point(p.country, p.crop, p.year, p.tonnes, p.attainable, p.year == 2005)
              for p in grow("B", "rice", 0.01, range(1990, 2010))]  # fmt: skip
    assert 2005 not in [k[2] for k in build(capped, {}, range(1990, 2010)).keys]


def test_fertilizer_uses_the_latest_earlier_value():
    ex = build(grow("A", "wheat", 0.0, range(1990, 2005)), {("A", 1997): 99.0}, range(1999, 2004))
    assert np.isclose(ex.x[0, FEATURES.index("log_fertilizer")], math.log1p(99))
    assert np.isnan(ex.x[-1, FEATURES.index("log_fertilizer")])


def test_conformal_width_covers_the_requested_share():
    rng = np.random.default_rng(0)
    actual = np.exp(rng.normal(0, 0.2, 2000))
    width = interval_width(np.ones(2000), actual, 0.8)
    assert 0.79 < np.mean(np.abs(np.log(actual)) <= width) < 0.82
