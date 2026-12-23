from hasad.check import against_wheat
from hasad.data import Point


def test_agreement_and_capped_rows_left_out():
    points = [
        Point("A", "wheat", 2000, 3.0, 5, False),
        Point("A", "wheat", 2001, 4.0, 5, False),
        Point("A", "wheat", 2002, 5.0, 5, True),
        Point("A", "maize", 2000, 1.0, 2, False),
    ]
    result = against_wheat(points, {("A", 2000): 3.0, ("A", 2001): 4.1, ("A", 2002): 9.0})
    assert result["pairs"] == 2
    assert result["mean_absolute_error_t_per_ha"] == 0.05
