import numpy as np

from hasad.data import Point
from hasad.inputs import growth_pairs, rank_correlation, summary


def test_growth_rates_per_year():
    points = [Point("A", "wheat", 2002, 2.0, 9, False), Point("A", "wheat", 2012, 4.0, 9, False)]
    pairs = growth_pairs(points, {("A", 2002): 50.0, ("A", 2012): 100.0}, "wheat", 2002, 2012)
    assert len(pairs) == 1
    assert np.isclose(pairs[0][1], np.log(2) / 10) and np.isclose(pairs[0][2], np.log(2) / 10)


def test_countries_missing_an_end_are_left_out():
    points = [Point("A", "wheat", 2002, 2.0, 9, False), Point("A", "wheat", 2012, 4.0, 9, True)]
    assert growth_pairs(points, {("A", 2002): 1.0, ("A", 2012): 2.0}, "wheat", 2002, 2012) == []


def test_rank_correlation_ignores_scale():
    a = np.arange(10.0)
    assert np.isclose(rank_correlation(a, a**3), 1.0)
    assert summary([(str(i), float(i), float(-i)) for i in range(30)])["spearman"] == -1.0
