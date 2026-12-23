import math

import pytest

from hasad.gap import years_to_reach


def test_already_there_and_no_progress():
    assert years_to_reach(9, 10, 0.05) == 0
    assert years_to_reach(1, 10, 0.0) is None
    assert years_to_reach(1, 10, -0.01) is None


@pytest.mark.parametrize("rate", [0.01, 0.03, 0.1])
def test_steady_growth(rate):
    years = years_to_reach(2, 10, rate)
    assert 2 * math.exp(rate * years) >= 8 > 2 * math.exp(rate * (years - 1))
